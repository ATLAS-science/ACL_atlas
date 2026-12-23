# ACL Authors Atlas

**Open the atlas: https://atlas-science.github.io/ACL_atlas/**

A map of the people of **ACL, the Annual Meeting of the Association for Computational Linguistics**: the best known yearly
conference on computers and human language, held since 1963. Its papers are about programs that translate, answer questions,
find facts in texts or talk with people.

- Every circle is a person who took part in ACL.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's ACL papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

Every meeting with published papers: 1963, 1975 and each year from 1979 to 2026. The exact numbers of the current
build are in [`data/stats.json`](data/stats.json).

- **Papers**: long and short papers, posters, system demonstrations, the *Industry Track*, the *Student Research Workshop*
  and *Findings of ACL* (good papers that did not fit into the main programme, since 2021). The person card names the part.
- **Programmes**: sessions, session chairs, invited talks and panels, where a programme was found (see below), and tutorials.
  They are shown with a label and counted apart from the papers.
- **Journal papers**: papers of the journals *TACL* and *Computational Linguistics* that were presented at the conference (2013-2020, 2023-2026).
- **Workshops**: 111 workshops that were held only together with ACL are atlases of their own, because they have
  their own organizers. The list is in [WORKSHOPS.md](WORKSHOPS.md). Their papers are not counted as ACL papers.
  Workshops that were also held with other conferences are in
  [NLP-Workshops_atlas](https://github.com/ATLAS-science/NLP-Workshops_atlas) and
  [ML-Workshops_atlas](https://github.com/ATLAS-science/ML-Workshops_atlas).

## Where the data come from

- [ACL Anthology](https://aclanthology.org/), the open library of the society ([its data](https://github.com/acl-org/acl-anthology), read 2026-12-23):
  the papers, their authors and the books of the workshops.
- [dblp](https://dblp.org/db/conf/acl/), the computer science bibliography (dump of 2026-12-22, licence CC0).
  dblp gives every author an id of their own, so two people with the same name stay two circles. All years were compared
  with it on 2026-12-23, and the few works only dblp has were added (`data/sources/extra-acl.tsv`).
- [Sites of the conferences](https://github.com/acl-org), kept by the society: the programmes. Each file in `data/programme/` names its page.

## What is missing

- The papers of 1964-1974 and 1976-1978: these meetings had no printed proceedings.
- The programmes (sessions, chairs, invited talks) of 1979-2002 and 2021; the sessions of the papers of 2022 and 2024-2026.
- The session chairs of 2003, 2008, 2013, 2014, 2020 and 2023: the pages found do not name them.
- The organizers of 67 workshops, most of them before 2010. A workshop has a map here when at
  least one of its meetings has five or more known papers and talks.
- Some author names fit no single person in dblp and are written as printed.

Do you know something that is missing or wrong? Press "Suggestions & corrections" on the page, or open an
[issue](https://github.com/ATLAS-science/ACL_atlas/issues).

## Files

| File | What it is |
|---|---|
| `docs/` | the web page; `docs/parts/`: its data in small parts, loaded when you come closer or choose a person (`tools/atlas_parts.py`) |
| `data/programs/acl<year>.txt` | the papers and the programme of one conference, one line each ([format](data/programs/README.md)) |
| `data/workshops.yaml` | the list of conferences: number, dates, place |
| `data/sources/extra-acl.tsv` | the works only dblp has |
| `data/sources/workshop-*.tsv`, `hosts.tsv` | the workshops and what was given there |
| `<workshop>/data/`, `docs/<workshop>/` | the data and the page of one workshop |
| `tools/import_dblp.py` | writes the programme files |
| `data/programme/`, `tools/add_programme.py` | the programmes, and the tool that adds them to the programme files |
| `tools/build_atlas.py`, `tools/check_atlas.py` | build and check the atlas (the same in all [conference atlases](CONFERENCE-ATLAS.md)) |
| `tools/import_workshops.py`, `tools/build_workshops.sh` | write and build the workshops |

To rebuild: `pip install -r requirements.txt`, then `python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
