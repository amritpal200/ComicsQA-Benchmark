# ComicsQA Explorer

A local walkthrough of the saved PopManga → Comic Knowledge Graph → Comic Reasoning Language pipeline. It uses Python 3.8+ and a current browser. No package installation or model server is required.

From `ComicsQA_Benchmark/Code`:

```bash
python3 visualization/server.py
```

Open **http://127.0.0.1:8765**. If Python is running on a remote machine, forward remote port **8765** in VS Code's Ports panel or use an SSH tunnel from your laptop:

```bash
ssh -N -L 8765:127.0.0.1:8765 YOUR_SSH_HOST
```

If port 8765 is already in use, run `python3 visualization/server.py --port 8766` and open **http://127.0.0.1:8766/release**. Forward remote port **8766** if needed.

The server binds to loopback. The default benchmark root is `/data/151-3/comics/ComicsQA_Benchmark`. Use `--root /path/to/ComicsQA_Benchmark` for another artifact root and `--images /path/to/images` if the dataset images live elsewhere. The graph and companion loaders still enforce their existing input contracts. Restart the process after replacing a saved artifact since it caches the most recent chapter worlds.

## Browse ComicsQA v0

Start the same server and open **http://127.0.0.1:8765/release**, or click **Browse v0** in the graph explorer. The browser reads the saved `release/comicsqa_v0` under the data root. Use `--release /path/to/release` to point at another compatible snapshot.

- **Questions** shows the recorded answer, options, tags, and saved evidence pages for each item. Search by question, answer, chapter, or ID and combine the metadata filters.
- **Comic pages** shows each page cited by the matching questions once. The category labels on each card describe those questions. They can overlap on one page. Click an image to open it and inspect linked questions or move through the chapter.
- **My page labels** accepts comma-separated labels on any opened image. The page-label filter applies in the gallery, and **Export page labels** downloads them as JSON keyed by page ID. Labels are stored in the browser and are specific to its origin and benchmark version.

The v0 snapshot contains 7,434 questions across 50 chapters, including 491 experimental items. Its saved manifest reports that release approval is pending. The gallery resolves the saved 1-based evidence positions through the core chapter's ordered page IDs.

To validate v0 questions and gallery filtering against the saved data:

```bash
PYTHONPATH=visualization PYTHONDONTWRITEBYTECODE=1 python3 -c 'from server import Explorer,DEFAULT_ROOT; print(Explorer(DEFAULT_ROOT).release_catalog().decode())' \
  | node visualization/test_release.js
```

## Walk through Dragon Ball, chapter 2

1. **Chapter overview** opens with named characters, all 14 supplied pages, appearances, shared-page links, and page order. Select Bulma to highlight her links. Select **Focus here** and change the hop limit to see a larger or smaller neighborhood.
2. **Dialogue & speakers** opens on the current page. Follow a text region to the appearance it is linked to, then follow that appearance to a character identity. **Page regions** exposes panels, text regions, appearances, and tails. **Page sequence** connects the chapter and its ordered images.
3. Use **Supporting page**, **Node types**, and **Relation types** to simplify the graph. The page filter matches saved support pages. Drag the background to pan. Use the zoom buttons or Ctrl/Command + scroll to zoom. **Fit graph** restores the entire filtered view. Dense views show their edge counts and let you load more.
4. Open an edge to inspect its original fact, premises, and supporting pages. A shared-page edge connects two identities and retains the page as the third argument in the saved fact. It describes co-presence on a page. Literal-valued name and alias fields are shown in the character record.
5. Open **Pages** for the original comic image, annotation layers, and OCR. Open **CRL lab** for executable examples and checked proofs. The chapter text count returns 183. The exact count of pages where Bulma speaks returns `UNKNOWN` when speaker coverage is incomplete.

The graph groups nodes by type. Comic page positions are 1-based in supplied image order. The workspace is an internal inspection tool and contains benchmark annotations and answer evidence.

## Smoke test

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s visualization -p 'test_*.py' -v
```

Tests use the saved benchmark root. Set `COMICSQA_TEST_ROOT` to use another copy.


To check the browser graph filters against the saved chapter with Node.js:

```bash
PYTHONPATH=visualization PYTHONDONTWRITEBYTECODE=1 python3 -c   "import json; from server import Explorer, DEFAULT_ROOT; print(json.dumps(Explorer(DEFAULT_ROOT).chapter('dragon-ball__c002')))"   | node visualization/test_graph.js
```
