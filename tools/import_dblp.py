"""Write the programme files of the ACL atlas from the ACL Anthology and dblp.

ACL is the Annual Meeting of the Association for Computational Linguistics. The society meets every year since 1963;
ACL 2026 is the 64th. The proceedings are printed since the 17th meeting (1979); the papers of the first (1963) and
the 13th meeting (1975) are in the Anthology too, the last ones in the journal of the society (J75-4).

The papers are not copied by hand. Two open catalogues are joined:
- the ACL Anthology (https://aclanthology.org/, data: https://github.com/acl-org/acl-anthology, licence CC BY 4.0), the
  library of the society itself: every paper of every year, with the names as printed;
- dblp (https://dblp.org/xml/, licence CC0), which gives every author a *dblp person id* ("pid"). Two people with the
  same name have different pids (dblp prints them "Wei Zhang 0015", "Wei Zhang 0001"), so the pid tells people apart.

Input files (the first one is made once and not kept in this repository):
  --table  one line per paper, TAB-separated: year, id in the Anthology, book (volume of the Anthology), title, authors,
           pages, dblp key. Authors are "Name#pid" joined by ";".
           An author has the pid of the same paper in dblp. When dblp does not have the paper, the pid comes from the
           ORCID number of the author, from the other ACL papers of the same person, or from the name when only one dblp
           person has it; otherwise the pid is empty and the name is shown as printed.
  data/sources/extra-acl.tsv   the same columns: works the Anthology lacks and dblp has, for example the companion
           volume of 2001 (Student Research Workshop and tutorials).

The parts of the conference (BOOKS below): the main papers, long and short; the Student Research Workshop, which is a part of
ACL with the same organizers; posters, demonstrations, the Industry Track; the tutorials (shown as talks); and Findings of ACL
(since 2021), the papers that the reviewers accepted beside the main programme.
The books of the workshops held with ACL are atlases of their own (tools/import_workshops.py).

Run:  python3 tools/import_dblp.py --table acl-papers.tsv
It writes data/programs/acl<year>.txt and the dblp ids of all people at the end of data/people.yaml.

How a person is written in a programme file: "Wei Zhang {Wei Zhang Dblpgcxccffyfb}".
The page shows the name as printed ("Wei Zhang").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Wei Zhang 0015"
SRC = DATA / "sources"
READ = "2026-12-23"
# the parts of a conference: id, kind (see CONFERENCE-ATLAS.md), name shown with every work
TRACKS = [("poster", "poster", "Poster Sessions"),
          ("demo", "demo", "System Demonstrations"),
          ("posterdemo", "demo", "Interactive Posters and Demonstrations"),
          ("industry", "industry", "Industry Track"),
          ("srw", "paper", "Student Research Workshop"),
          ("findings", "paper", "Findings of ACL")]
BOOKS = {"P03-2": "srw", "P04-2": "srw", "P05-2": "srw", "P06-3": "srw", "P07-3": "srw", "P08-3": "srw", "P09-3": "srw",
         "P10-3": "srw", "P11-3": "srw", "W12-33": "srw", "P13-3": "srw", "P14-3": "srw", "P15-3": "srw", "P16-3": "srw",
         "P17-3": "srw", "P18-3": "srw", "P19-2": "srw", "2001-srw": "srw",
         "P06-2": "poster", "P07-2": "poster",
         "P04-3": "posterdemo", "P05-3": "posterdemo", "P06-4": "demo", "P08-4": "demo", "P09-4": "demo", "P10-4": "demo",
         "P11-4": "demo", "P12-3": "demo", "P13-4": "demo", "P14-5": "demo", "P15-4": "demo", "P16-4": "demo", "P17-4": "demo",
         "P18-4": "demo", "P19-3": "demo",
         "P08-5": "tutorial", "P09-5": "tutorial", "P10-5": "tutorial", "P11-5": "tutorial", "P12-4": "tutorial",
         "P13-5": "tutorial", "P14-6": "tutorial", "P15-5": "tutorial", "P16-5": "tutorial", "P17-5": "tutorial",
         "P18-5": "tutorial", "P19-4": "tutorial", "2001-tutorials": "tutorial"}
PARTS = [("findings", "findings"), ("-srw", "srw"), ("-demo", "demo"), ("-industry", "industry"), ("-tutorials", "tutorial")]
# talks and panels printed in the early proceedings between the papers
INVITED = {"P86-1002", "P86-1027", "P93-1013", "P93-1025", "P93-1030", "P94-1005", "P94-1037", "P96-1007", "P96-1023", "P99-1003"}
PANEL = {"P80-1006", "P80-1017", "P80-1032", "P81-1006", "P84-1039", "P84-1042"}


def code(pid):
    """a dblp person id in letters: "67/2499-3" -> "Dblpghxcejjyd" """
    table = {"/": "x", "-": "y", **{str(i): "abcdefghij"[i] for i in range(10)}}
    return "Dblp" + "".join(c if c.isalpha() else table.get(c, "y") for c in pid.lower())


def clean_title(t):
    t = re.sub(r"</?(i|b|sub|sup|tt|span)[^>]*>", "", html.unescape(t)).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in ("@", "#"):
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def number(f):
    """the number of a paper in its book: "2024.acl-long.12" -> 12, "P07-2014" -> 14 """
    m = re.search(r"\.(\d+)$", f[1]) or re.search(r"-\d(\d{3})$", f[1])
    return int(m.group(1)) if m else 10 ** 6


def part(f):
    """the part of the conference a paper belongs to ("" = the main papers)"""
    if f[2] == "P07-2" and number(f) <= 13 or f[2] == "P03-2" and number(f) >= 14:   # books with two parts
        return "demo" if f[2] == "P07-2" else "posterdemo"
    return BOOKS.get(f[2]) or next((p for end, p in PARTS if end in f[2]), "")


def read_tsv(path):
    return [(ln.split("\t") + [""] * 7)[:7] for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("# ")]


class People:
    """Writes the authors of a record as "Name {Main Name Dblp...}" and remembers their dblp ids."""

    def __init__(self, lines):
        spell = collections.defaultdict(collections.Counter)
        for f in lines:
            for a in html.unescape(f[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid:
                    spell[pid][SUFFIX.sub("", name).strip()] += 1
        self.main = {pid: min(c, key=lambda n: (-c[n], n)) for pid, c in spell.items()}
        self.pid_of = {}

    def write(self, authors):
        out = []
        for a in html.unescape(authors).split(";"):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if pid:
                full = f"{self.main[pid]} {code(pid)}"
                self.pid_of[name_key(full)] = pid
                shown = f"{shown} {{{full}}}"
            if shown and shown not in out:
                out.append(shown)
        return out


def write_ids(path, pid_of, mark=MARK):
    """the dblp id of every person, after the decisions made by hand"""
    head = path.read_text(encoding="utf-8").split(mark)[0].rstrip() if path.exists() else ""
    if not re.search(r"(?m)^info:", head):
        head += "\n\ninfo:"
    body = [f'  - {{id: {k}, dblp: "{pid_of[k]}"}}' for k in sorted(pid_of)]
    path.write_text(head.lstrip() + "\n" + mark + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{path}: {len(body)} dblp ids")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    args = ap.parse_args()
    extra = read_tsv(SRC / "extra-acl.tsv")
    lines = read_tsv(args.table) + extra
    from_dblp = {f[1] for f in extra}
    who = People(lines)
    by_year = collections.defaultdict(list)
    for f in lines:
        by_year[int(f[0])].append(f)
    for year, recs in sorted(by_year.items()):
        page = {1963: "volumes/1963.earlymt-1", 1975: "volumes/J75-4"}.get(year, f"events/acl-{year}")
        head = [f"# ACL {year}", f"# source: https://aclanthology.org/{page}/ (data of the ACL Anthology,"
                f" https://github.com/acl-org/acl-anthology, read {READ})",
                f"# the ids of the authors: https://dblp.org/db/conf/acl/ (dblp XML dump https://dblp.org/xml/, read {READ})"]
        if any(f[1] in from_dblp for f in recs):
            head.append(f"# works that only dblp has: {sum(f[1] in from_dblp for f in recs)} (data/sources/extra-acl.tsv)")
        parts, left, seen = collections.defaultdict(list), [], {}
        for f in sorted(recs, key=lambda f: (f[2], number(f), f[1])):
            title, people, where = clean_title(re.sub(r" \[abstract\]$", "", f[3])), who.write(f[4]), part(f)
            session = re.match(r"Proceedings, 13th Annual Meeting.*\(\d: (.+)\)$", title)
            if session:                                       # the printed parts of the meeting of 1975
                parts[where].append(f"@session {session.group(1)} |")
                continue
            if not people:
                left.append(f"# front matter, left out: {title}")
                continue
            if title.startswith("RETRACTED: "):
                left.append(f"# taken back by the publisher, left out: {title[11:]}")
                continue
            if seen.get(title_key(title), people) != people:      # two papers of different people with one title
                title += f" ({SUFFIX.sub('', f[4].split('#')[0]).split()[-1]})"
            if title_key(title) in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen[title_key(title)] = people
            if where == "tutorial":
                title = "@talk Tutorial: " + title
            elif f[1] in INVITED or title.startswith("Invited Talk: "):
                title = "@invited " + title.removeprefix("Invited Talk: ")
            elif f[1] in PANEL or title.startswith("Panel: "):
                title = "@panel " + title
            parts[where].append(f"{title} | {'; '.join(people)}")
        body = list(parts.pop("", []))
        for tid, kind, name in TRACKS:
            if parts.get(tid):
                body += [f"@track {kind} {name}"] + parts.pop(tid) + ["@track"]
        if parts.get("tutorial"):
            body += ["@session Tutorials |"] + parts.pop("tutorial")
        if parts:
            raise SystemExit(f"{year}: unknown part {sorted(parts)}")
        head.append("# GAP: no session chairs (the proceedings do not name them)." if year == 1975 else
                    "# GAP: no sessions or session chairs (the proceedings list the papers only).")
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {len(seen)} works, {len(left)} left out")
    write_ids(DATA / "people.yaml", who.pid_of)


if __name__ == "__main__":
    main()
