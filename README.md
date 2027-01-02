# CoreQuarry

<IMG ALIGN="Right" SRC="logos/CoreQuarry_isometric_logo.svg" ALT="CoreQuarry" height=150>

*A search and retrieval engine for humans and [agents](README-AGENTS.md) built to run on the hardware you already own.*

Source: <https://github.com/re-Isearch/CoreQuarry> · Licensed under the [Apache License 2.0](#license)

**NEWS**
We will be presenting at FOSDEM '27

- Beyond Big Tech Search: Towards a Sovereign Digital Knowledge Commons, Sunday 31 January, 11:20–11:50 H.2215 <https://fosdem.org/2027/schedule/event/fosdem-2027-12889-beyond-big-tech-search-towards-a-sovereign-digital-knowledge-commons/>
- The Hunt: Rethinking Retrieval for Agentic AI, Sunday 31 January, 15:16–15:36 UB2.252A
<https://fosdem.org/2027/schedule/event/fosdem-2027-12879-the-hunt-rethinking-retrieval-for-agentic-ai/>


**Contents:** [Releases](#releases) · [What it is](#what-it-is) · [Why local-first](#why-local-first) · [What you get](#what-you-get) · [Why did we develop this](#why-did-we-develop-this)  · [Why Textual Graphs](#why-textual-graphs) · [HNSW and HARE](#hnsw-and-hare-two-numerical-access-methods) ·  [Where it's used](#where-its-used) · [Quickstart](#quickstart) · [Why it works this way](#why-it-works-this-way) · [What this repository is built from](#what-this-repository-is-built-from) · [Building, installing and developing](#building-installing-and-developing) · [Learn more](#learn-more) · [Thanks](#thanks)

## Releases

**[CoreQuarry v1.0.0-rc.2](https://github.com/re-Isearch/CoreQuarry/releases/tag/v1.0.0-rc.2)** is the current tested source pre-release. It includes Schmate's OffsetFile writer fairness fix, preventing incoming readers from starving queued writers while preserving concurrent shared reads. The full integrated regression suites passed on Linux CI and maintainer-tested macOS (45/45 Schmate and 24/24 IB tests on each platform), and the repeated OffsetFile regression passed 20/20 on each. See the release notes for build instructions, validation details and exact pinned component revisions.

Companion component pre-releases:

- [IB — corequarry-v1.0.0-rc.1](https://github.com/re-Isearch/ib/releases/tag/corequarry-v1.0.0-rc.1) — lexical and structural retrieval; the pinned IB revision is unchanged in RC.2.
- [Schmate — corequarry-v1.0.0-rc.2](https://github.com/re-Isearch/Schmate/releases/tag/corequarry-v1.0.0-rc.2) — numerical retrieval, HNSW and experimental HARE.

The previous [CoreQuarry v1.0.0-rc.1 release](https://github.com/re-Isearch/CoreQuarry/releases/tag/v1.0.0-rc.1) remains available.

Use the tagged recursive checkout for the reproducible, tested integration snapshot; `main` is the ongoing development branch and may differ.

## What it is

CoreQuarry is a hybrid search and retrieval engine. Point it at a folder of documents, PDFs, Office files (such as ODF), XML, JSON, BRAT annotations, BibText, email (or nearly whatever you may have, even TAGML), and it indexes them without needing to flatten everything into a generic blob. It keeps track of where things sit inside a document: which paragraph, which field, which speaker, which record. The engine exposes the full topomorphy of underlying structural architecture and relational connectivity.

That structure stays available at query time, so a search can return a phrase, the section it appeared in, the person who said it, or the record it belongs to, depending on what's being asked for. Everything is reduced to a single address space and spans upon which we provide a powerful query algebra..

It combines three kinds of search in one engine:
- Keyword search
- Structural search (fields, paths, overlaps, record boundaries)
- Semantic vector search, with a choice of HNSW or HARE numerical retrieval.

Most tools make you stitch two or three separate systems together to get all of that. CoreQuarry treats them as one problem. IB's PatArray-based lexical retrieval and Schmate's numerical retrieval address the same global positions (GPs) and spans, so they participate in a common query algebra. Semantic retrieval does not replace the original information space.

And it runs *entirely on your own hardware*. No cloud service, no API key, no data leaving the building. That isn't a privacy feature bolted on afterwards; it's the reason the engine is built the way it is.

It's also built to be queried by something other than a person. Alongside the usual boolean operators, CoreQuarry adds ones like `PROMOTE`, `DEMOTE`, and `MAYBE`, designed for an LLM or agent to [construct and refine a search plan step by step](https://github.com/re-Isearch/CoreQuarry/blob/main/docs/The_Hunt.md), rather than a human typing one query and reading the results. See [Where it's used](#where-its-used) below.

## Why local-first

Most "AI-powered search" today means sending your documents somewhere else (a hosted vector database, an LLM provider's API, etc.) for chunking and embedding. Which means your data crosses infrastructure you don't control, sits under legal jurisdictions you might not have chosen, and depends on a vendor's pricing and API both staying the same.

CoreQuarry exists to see how much of that dependency is actually necessary. It runs the full hybrid retrieval stack, keyword, structural, and semantic, on a laptop, or on something considerably smaller. We've benchmarked it on a single-board computer that draws about 50 watts.

If your organization needs its search to keep working during a network outage, or needs to be certain that sensitive documents never touch a third party's servers, that's the problem this was built to solve.


## What you get

- **Nothing must leave your infrastructure:** Documents, queries and any embeddings you generate can stay on hardware you control.
- **No vendor to get locked into:** There's no proprietary API to migrate away from if pricing or terms change.
- **Works offline, indefinitely:** Useful if a service needs to survive a regional outage, or simply never has a connection to begin with.
- **Ranking you can inspect:** You can see exactly why a result scored the way it did, rather than trust a black box.
- **Runs on hardware you probably already have:** A laptop is enough to get started; it also runs on edge devices with a fraction of that power.

## Why did we develop this

The Industry Consensus seems to crave Multi-Gigawatt datacenters, trillion-dollar market caps, and filling massive warehouses—if not actual outer space—with an endless arrays of power-hungry GPUs. From worrying about climate distruption now Everyone seems busy trying to figure out how to nuclear-power a cluster of 100,000 GPUs just to parse human intent. Scale at all costs.

We, by contrast, are looking the exact opposite way. We want to know: how much production-grade retrieval performance can one extract from the bare metal sitting right in front of us, off-the-grid and entirely sovereign?

**The Goal**: Squeezing maximum structural intelligence, deterministic precision, and state-of-the-art neural intent out of local, edge, and consumer hardware. 

CoreQuarry is a return to sane systems engineering: maximizing localized hardware to achieve identical semantic depth and absolute structural precision without a cloud tether.

Retrieval-Augmented Generation (RAG) was introduced by Meta AI in 2020 to solve the issue of Large Language Models hallucinating and lacking up-to-date knowledge. It works by fetching relevant facts from an external database and merging them with the user's prompt, though early versions suffered from fragmentation and retrieval errors, leading to RAG 2.0-- adding lexical search, knowledge graphs and an agentic loop-- and lately some so-called 3.0 architectures (orchestration).  At the heart of most of these systems is a traditional structureless lexical search using an inverted index and score normalization using BM25 or TD-IDF. These systems don't use structure or position since their basic algorithms are inadaquate to the task. They build instead on the notion that Reciprocal Rank Fusion (RRF) and a re-ranker-- like ColBERT--  can make up for the loss.  We advocate, by contrast, deterministic, context-aware structure traversal. The engine should treat  a document not as an arbitrary bag of words or vector space, but as a rigid multi-dimensional map.  A positional index acts like a persistent physical grid. It allows the generation engine to mathematically trace a fact back to its coordinates. Location-storing structural engines can map the exact geometric coordinate of every string, completely eliminating guessed or hallucinated citations.

CoreQuarry, in this sense, is not a vector data or RAG framework but a knowledge excavation platform. It is built around a novel hybrid knowledge retrieval engine which emerged in 2026 from Project Schmate (שמאטע) for re-Isearch. It unifies lexical, structural, and semantic search into a single, high-performance platform. Unlike existing vector databases or traditional search engines, it supports true positional indexing, structure-aware queries, and typed object retrieval, enabling precise and contextually-aware search over heterogeneous document corpora. By leveraging memory-mapped, append-only indexes and a two-tier address-based caching system, the engine achieves extremely low memory footprints while scaling to handle complex, hybrid RAG queries on consumer hardware, including laptops and edge devices. 

Our design paradigm is especially suited to the emerging next generation of **LLM** and **RL agents**. Agents need more than keyword matching. They need to express relationships: this term occurs inside that field, these concepts appear near each other, this phrase comes before that phrase, these facts belong to the same structural element. Positional and structural operators let an agent ask about the shape of information, not merely its presence.

LLMs, by contrast, tend to see retrieved text as relatively flat. Once content is turned into tokens, chunks, or embeddings, much of the original document structure—fields, containment, adjacency, order, hierarchy—can become weak or implicit. An LLM may infer those relationships, but inference is not the same as querying them precisely. Information signals for context are literally thrown out but to have downstream processes try to re-infer what may have originally been there.

Structural and positional search gives, by contrast, an agent a way to preserve that information before generation: retrieve the right relationship, not just the right words. For agentic search, operators such as NEAR, BEFORE, PEER, WITHIN, and field constraints are therefore not syntactic luxuries; they are tools for turning a flat language model into a much more precise information-seeking system.

CoreQuarry is built to act as the mathematically precise, structurally permanent bedrock underneath whatever model generation layer you choose to run. It tracks exact physical positions of terms, structures (implicit and explicit via SGML, XML, TAGML, JSON etc), and document schemas. An agent looking for an exact structural match gets a perfect algorithmic return, while the Schmate sub-engine handles the semantic search alongside it.

- This paradigm lets the agent actively construct and refine expressive retrieval plans using Boolean, structural, positional, scoring, and relaxation operators.
- The key idea is that the agent is no longer just consuming retrieved context. It is programming the retrieval process:
> "RAG gave LLMs documents. CoreQuarry  gives agents a retrieval algebra."


To this end:

* CoreQuarry uses positional ranking rather than just BM25-based ranking (which is merely a Bag-of-Words retrieval model summing individual term contributions without concern for their position withing a corpus). Because BM25 lacks positional awareness, it cannot distinguish between different meanings that depend on word order or positional context.

* Structure-Preserving Indexing: Unlike conventional vector databases and many RAG systems that flatten documents into chunks or JSON records, CoreQuarry preserves document structure during indexing. Sections, headings, positional relationships, metadata, object types, and document hierarchies remain available to the query engine.

See our Constitution/Manifesto (in docs/CoreQuarryManifesto.pdf)

<PRE>
CoreQuarry / IB
    authoritative information and GP/span coordinates
    PatArray lexical retrieval (SIS + sorted occurrence addresses)
    structural and typed-field retrieval
    record visibility / query algebra / source presentation
                         |
             optional numerical access
                         |
                       Schmate
    model management / embedding and chunk semantics
    original label and offset associations
    per-field backend and model discovery
              /                     \
        enhanced HNSWlib              HARE
        graph-based ANN               graph-free packed scan
        graph maintenance             residual refinement
        sharded indexes               immutable segments
              \                     /
                shared GP/span results
                         |
              IB's common result algebra
</PRE>

## Why Textual Graphs

They provide an organic, bottom-up model that respects how information is actually written. Instead of forcing text into strict entities and predicates it treats documents, paragraphs, and words as interconnected nodes based on proximity, syntax, and shared vocabulary.
- Zero Upfront Ontology: They completely bypass the "ontology trap." There is no need to spend months defining what a "Product" or "Employee" is. The schema is entirely self-assembling, derived directly from the source text.
- Preserves Natural Context: Words carry nuance based on the sentences around them. By mapping document hierarchies (e.g., Document ➔ Section ➔ Paragraph ➔ Sentence), the exact context the author intended is preserved, rather than flattening it into a generic node.
- Low Maintenance Overhead: When a document updates or a new one is added, you don't risk breaking a fragile reasoning engine. You simply re-index the file. The graph evolves naturally as your text library grows.
- Excellent Alignment with LLMs: Modern LLMs are trained on text patterns, not databases. Passing an LLM a sub-graph of naturally written, highly relevant text paragraphs is far more effective than feeding it a string of parsed triples like [Entity] -> [Property] -> [Value].

Knowledge graphs can also be represented directly in text: JSON-LD, RDF etc.  These formats serialize a network of interconnected triples, where every piece of data is broken down into simple, directed, labeled relationships: subject, predicate, object.

1. Zero-ETL Graph Traversals
In a traditional **"graph"** setup, you parse text, run an ETL pipeline, and load it into a graph database before you can query it.
With serialized text graphs (like JSON-LD), the file structure itself provides the pointers. A simple recursive script or a lightweight JSON parser can immediately walk from a Subject (the root object) down to a Predicate (the key) and into the Object (the nested value or array).

2. High-Fidelity Graph-to-LLM Context
When you pass a standard knowledge graph's data to a Large Language Model, you usually have to "verbalize" it (turn triples back into sentences), which often sounds clunky.
But formats like JSON-LD are native native languages for LLMs. Modern code-generation and reasoning models are deeply trained on JSON syntax. Passing a snippet of a JSON-LD textual graph gives the model flawless structural hierarchy and explicit semantic definitions simultaneously.

3. Infinite Scalability via Fragmented Files
Instead of hosting one massive, volatile graph database in memory, you can split your knowledge base into millions of discrete text files (e.g., one JSON-LD file per product, person, or document).

Since the CoreQuarry platform (IB) is fully agnostic it can be used for any Labeled Property Graph (LPG): navigation is navigation.  Under the hood these are just spans upon a coordinate space so its just algebra.

## Vectorise less — and make the vectors mean more

Most RAG architectures begin with an assumption that is rarely questioned: if text can be embedded, embed it.
Split every document into chunks, project every chunk into the same high-dimensional vector space, and use nearest-neighbour search to decide what is relevant.

CoreQuarry takes a different view.

A document already tells us which parts are intended to carry different kinds of meaning. In a scientific paper, for example, the abstract has a very different function from the methods section, a mathematical expression, a table, a bibliography or a paragraph containing precise domain terminology.

There is no reason that all of these structures need to become vectors.

We might choose to vectorise the abstract precisely because an abstract is a semantic projection of the paper. Its language is usually broader and more descriptive: it says what problem the paper addresses, what approach it takes and what it concludes. That makes it a useful bridge between the relatively general language of a user's question and the much more specialised language of the paper itself.

The vector therefore does not replace the document. It locates it.

Once semantic similarity has identified a promising abstract, CoreQuarry can move from semantic space back into textual space. The abstract remains anchored to the paper from which it came. Structural, positional and lexical retrieval can then locate the particular section, terminology, evidence, citation or passage required to answer the question.
This produces a division of labour:

**Vectors answer: “What is this document about?”**

**Textual structure answers: “Where, exactly, is the evidence?”**

This is also important for the geometry of the vector index itself.

Dense embeddings typically occupy hundreds or thousands of numerical dimensions. The purpose of those dimensions is to arrange texts so that semantically related representations occur near one another. But high dimensionality does not give us unlimited semantic capacity.

As a vector collection grows, several effects become important.

Long or heterogeneous pieces of text must compress many meanings into a single fixed-size representation. Distinct topics can therefore be averaged together: the representation says something approximately true about the whole while becoming less discriminative about any particular part.

Embedding spaces can also be anisotropic: vectors occupy some regions and directions much more densely than others rather than using the available space uniformly. And in high-dimensional nearest-neighbour spaces, some vectors can become “hubs”, appearing as near neighbours of disproportionately many queries. As the population becomes larger and more heterogeneous, neighbourhoods can therefore become increasingly crowded and similarity margins increasingly difficult to interpret.


We can use **semantic collapse** as a practical term for the resulting loss of useful discrimination: texts which are importantly different begin to look insufficiently different to the retrieval system.

Selective vectorisation attacks the problem before search even begins.

Instead of filling one semantic space with every arbitrary chunk of every document, CoreQuarry can construct a smaller, semantically purposeful population of vectors over chosen structures.

An abstract vector is compared with other abstract vectors.

A document description can be compared with other document descriptions.

A particular annotated structure can have its own semantic representation where that representation is useful.

The embedding dimensionality may remain exactly the same—768 dimensions are still 768 dimensions—but the **occupancy of that space changes**. We are placing fewer, more comparable objects into it, and asking the embedding model to represent a narrower semantic function.

CoreQuarry is not primarily trying to reduce the mathematical dimensionality of the embedding. It is reducing the **semantic dimensionality of the problem presented to it**.

This changes vector search from the universal representation layer into one specialised operator within a larger retrieval algebra.

And that may be one of the most important consequences of textual graphs: **structure allows us to decide what should become a vector, rather than assuming that everything must become one.**

## HNSW and HARE: two numerical access methods

Schmate supports two alternative numerical access methods over the
same underlying source coordinates.

| | Enhanced HNSW | HARE (experimental) |
|---|---|---|
| Retrieval | Graph-based ANN traversal | Graph-free packed coarse scan and residual refinement |
| Persistent namespace | `.hix` (with optional shards) | `.hare` directory with a manifest and immutable segments |
| New namespace configuration | `M > 0` | `M = 0` |
| Source reference | Original IB GP/span via label/offset | The same original IB GP/span via label/offset |

HARE removes the graph and its construction/maintenance requirements.
It scans a compact numerical representation and refines the candidate
shortlist. Its current L2 kNN backend uses packed coarse signs and
2–6 residual bits per dimension. For example, at 1,024 dimensions and
six residual bits, a numerical row occupies 912 bytes plus 44 bytes of
bound metadata, compared with 4,096 bytes for the original FP32
embedding. This excludes file headers, separate sidecars, source text,
model weights and runtime memory. It is not a claim about total memory
or a universal performance advantage over HNSW.

The two methods are interchangeable at the retrieval interface, not
on disk. A field's existing persistent metadata selects its backend
and model before any numerical structures are opened. New fields
follow the configuration defaults. To maintain both representations
over the same source span, assign different field names; a HIX and a
HARE namespace under the same physical field stem is an error.

Opening an IB database or running a purely lexical query does not
require loading an embedding model or allocating a vector index.
Numerical retrieval returns coordinates, not fixed text chunks.
Text is reconstructed only when needed for presentation or explicit
source inspection. The retrieval granularity is determined by the
query and the structural algebra, rather than by the chunks used to
generate the vectors.

HARE is opt-in in the current development snapshot. The integrated
read/write path, coordinate-only retrieval and source inspection have
been tested on an Apple M1 Pro. HNSW remains available; no existing
index is automatically converted. See the [Schmate README](https://github.com/re-Isearch/Schmate)
and [HARE build instructions](#building-with-hare).

### Models

Any field/path can use a configured embedding model and its own
numerical hyperparameters. IB has three named vector datatypes
(`vector`, `vector_2`, `vector_3`) and a raw-vector datatype
(`vector_raw`). The historical HNSW datatype spellings remain
aliases, not backend selectors. Raw-vector support is not a claim
that every backend supports every raw-vector operation.

For example in Patent search (using 2 models):

* Model #1 (General Text Model): patembed-large (GGUF). 
- ➔ Abstract with ef_construction=200
- ➔ Claims with ef_construction=400 (deeper search for strict legal phrasing)

* Model #2 (Vision Model): Qwen3
-  ➔ Powers HNSW Index D (Drawings field path)
-  ➔ Powers HNSW Index E (Flowcharts field path)



## Where it's used

- **Grounding an LLM or RAG pipeline** with an exact passage instead of an arbitrary 500-byte chunk. Because CoreQuarry indexes structure rather than just text, it can hand back "the third paragraph of section four" instead of whatever window a generic chunker happened to cut.
- **Agentic, recursive search.** An agent can issue a query, look at what came back, and narrow or redirect the next one using CoreQuarry's own operators, rather than re-embedding and re-querying a vector store from scratch each time. That's a different shape of use than a person typing one search and reading the results, and it's the direction most of the engine's recent development has gone.
- **Large scientific and geospatial datasets.** Earlier versions of this engine's search core have indexed national genomic archives and observatory data, where records rarely look like tidy prose.
- **Legal, government and archival collections**, where knowing precisely where a result came from matters as much as finding it.
- **Edge and embedded deployments** with no spare GPU and no guaranteed network connection: field equipment, offline research stations, point-of-sale systems.

It delivers:
* A powerful query algebra fusing the benefits of NoSQL, Graph and semantic search. It explicitly shifts the paradigm from simple query-response retrieval to a programmable retrieval algebra.  
* Immutable Infrastructure: On-prem code bases can be frozen in time, ensuring that search and retrieval tools remain functional and identical for decades.
* Offline Resiliency: Many services must function during regional internet outages or infrastructure failures; local setups ensure internal search operations never go offline.
* Energy Efficiency: CoreQuarry is designed to enable highly capable local AI systems with a fraction of the energy consumption of conventional cloud deployments. By enabling operation at any point on the retrieval quality–efficiency frontier, CoreQuarry allows organisations to optimise not only for accuracy and cost, but also for energy consumption, deployment constraints, and digital sovereignty requirements.


## Quickstart

This walks through building CoreQuarry and running your first search. It assumes a Unix-like system (Linux or macOS) with `git`, `cmake`, and a modern C++20-capable compiler for the integrated Schmate build.

### 1. Get the code

```bash
git clone --recurse-submodules --branch v1.0.0-rc.2 https://github.com/re-Isearch/CoreQuarry.git
cd CoreQuarry
```

This checks out the tested RC.2 source snapshot. Omit `--branch v1.0.0-rc.2` to clone the ongoing development branch instead.

CoreQuarry is built from three of its own sub-projects (`ib`, `Schmate`, `bert.cpp`) plus the external `ggml` tensor library. `ggml` is now a pinned submodule like the rest, so the single clone command above brings in everything at a known-compatible set of versions. You don't need to clone it separately.

(See [What this repository is built from](#what-this-repository-is-built-from) for what each piece does.)

### 2. Build it

```bash
mkdir -p build && cd build
cmake ..
make
cd ..
```

This produces the command-line tools inside `ib/bin/`, including `quarry`, the main entry point.


### 3. Index something

```bash
./ib/bin/quarry index -d /tmp/corequarry-demo README.md
```

This builds an index from this repository's own `README.md` into `/tmp/corequarry-demo`. `-d` sets the index location. Point `index` at any folder of your own documents to try it on something real.

## 4. Search it

```bash
./ib/bin/quarry search -d /tmp/corequarry-demo -show knowledge
```

This searches the index you just built and shows the matching passage in context. `-show` prints the hit with a snippet of surrounding text rather than just a score.

This covers keyword and structural search. Semantic search layers on top once a model is configured, see [model paths](#model-paths) below, and the [Handbook](https://github.com/re-Isearch/ib/blob/main/docs/re-Isearch-Handbook.odt) in the `ib` repository for the fuller query syntax, including the agent-oriented operators mentioned above.


## Why it works this way

**Structure survives, instead of getting flattened.** Most search platforms convert a document into some intermediate form (commonly JSON), pull a few fields out of it for indexing, and store the rest as a blob to be re-parsed on every retrieval. CoreQuarry instead records where things live inside the original document and reconstructs them on request. That's also why it can take a document in as JSON and hand it back as XML: it isn't storing a copy of your JSON, it's storing the underlying structure your JSON happened to express.

**Position matters.** Conventional keyword search (BM25, the ranking behind most Lucene-based tools including Elasticsearch) scores a document by counting term occurrences, with no notion of where those terms sit relative to each other. A hundred-page document with "database" on page one and "engine" on page ninety-nine scores identically to one where the two words sit side by side. CoreQuarry's own ranking accounts for position instead, so proximity and structure genuinely count towards relevance. BM25-style normalization is available too, for cases like standard IR benchmarks where that's specifically what's being measured, but it isn't the default.

**Lexical and vector search share one engine, deliberately.** Most RAG pipelines embed everything into a single vector space, which tends to produce what's sometimes called semantic collapse: once a collection gets large enough, the vectors blur together and lose the distinctions that were obvious to begin with. CoreQuarry only vectorizes what actually benefits from it, typically prose fields, and gives other data types purpose-built indexes instead: phonetic matching for names, range indexes for dates, bounding boxes for geospatial data. A field only gets embedded if embedding it makes sense.



**It's fast, on hardware you already have.** The following are the existing HNSW benchmarks on an Apple M1 Pro (16GB RAM, no server-grade hardware) against 768-dimension vectors, not HARE benchmarks:

| Engine | Approx. QPS |
|---|---|
| Elasticsearch | under 2,000 |
| Qdrant | 1,000–3,000 |
| Milvus | 2,000–5,000 |
| FAISS | 5,000–10,000 |
| CoreQuarry | 13,000 |


On a single thread, comparing CoreQuarry's HNSW implementation directly against FAISS's own on a one-million-vector set: CoreQuarry sustains around 3,000 queries per second against FAISS's 200–600. Full methodology, further benchmarks, and results on lower-power hardware are in the [Briefing](docs/CoreQuarryBriefing.pdf).

For a separate, more recent numerical-retrieval workload, see the [RC.2 MS MARCO 100k benchmark on the M1 Pro](docs/benchmarks/rc2-msmarco-100k/README.md), with plots, exact-neighbour recall, HNSW (FP32 and Q8), HARE, managed retrieval, reproducibility commands and limitations. These results use 1,024-dimensional embeddings and are not directly comparable to the older 768-dimensional tests.

The follow-up [RC.2 MS MARCO scaling study (100k–500k, 1M pending)](docs/benchmarks/rc2-msmarco-scaling/README.md) uses nested corpus prefixes and the same 100 tuning queries, with provenance, latency, recall, coarse-scoring throughput and memory plots.


## What this repository is built from

CoreQuarry is the meeting point of three sub-projects, each usable on its own:

- **[`ib`](https://github.com/re-Isearch/ib)** is the core lexical and structural search engine, the part with the thirty-year history. It handles PatArray-based lexical retrieval, indexing, document structure, and query algebra on its own, with no vector search required.
- **[`Schmate`](https://github.com/re-Isearch/Schmate)** is the numerical retrieval engine, built on `bert.cpp`, `llama.cpp`, and two numerical backends: enhanced HNSWlib and HARE.
- **HNSWlib** (bundled inside Schmate) started as Yury Malkov's reference implementation and has been heavily optimised and extended with SIMD instructions and quantisation support.
- **HARE** (also in Schmate) is the alternative graph-free numerical backend, with compact encoded rows, SIMD coarse scanning, residual refinement and manifest-managed immutable segments.
- **[`bert.cpp`](https://github.com/re-Isearch/bert.cpp)** runs the embedding models that Schmate searches over, built on the [ggml](https://github.com/ggml-org/ggml) tensor library, with CUDA, Metal and Vulkan backends.


You don't need to think about this split day to day, `quarry` ties all three together, but it explains why the build needs several repositories rather than one, and why a lexical-only deployment is possible without the vector stack at all.

## Building, installing and developing

If you followed the [quickstart](#quickstart) above, you already have a working build. This section covers the parts that quickstart skips: where models live on disk, keeping submodules current, and a smaller-footprint option.


### Building with HARE

Use an integrated checkout with HARE-capable IB and Schmate revisions.
The ordinary build remains HNSW-capable; enable HARE explicitly:

```bash
cmake -S . -B build \
  -DBUILD_VECTOR_INDEX=ON \
  -DSCHMATE_BUILD_ENERGY_TESTS=ON \
  -DSCHMATE_ENABLE_HARE_READER=ON \
  -DIB_BUILD_SCORING_TESTS=ON
cmake --build build -j 4
```

The historically named HARE reader flag now enables the writer too.
The energy-test option currently supplies the HARE libraries on
supported POSIX GNU/Clang builds. The IB scoring-test option enables
the integrated IB regression suite. Run the tests in the corresponding
build subdirectories:

```bash
ctest --test-dir build/Schmate --output-on-failure
ctest --test-dir build/ib --output-on-failure
```

Use the Schmate `config_editor` to configure the embedding model and
numerical parameters. For a new HARE namespace choose `M=0`, L2 kNN,
a supported power-of-two embedding dimension (8–32768), 2–6 residual
bits, and a sufficient candidate budget in two-stage mode. Do not enable
extra index-side normalization, Matryoshka truncation or original-vector
rescoring for the current HARE backend. For HNSW retain a positive M.

For IB, place the configuration in `~/.ib/vector_config.bin` or
point a `[VECTOR]` (or `[VECTOR_2]` / `[VECTOR_3]`) section's
`project` setting at the directory containing `config.bin`.
System defaults live in `/etc/ib/vector_config.bin`; the previous
`hnsw_config.bin` names and HNSW configuration sections remain
compatibility fallbacks.

The diagnostic tools are separate but share the same source-coordinate
inspection code:

```bash
./ib/bin/quarry hix /path/to/DB.006.hix --header-only
./ib/bin/quarry hare /path/to/DB.006.hare
./ib/bin/quarry hare /path/to/DB.006.hare --audit-metadata
./ib/bin/quarry hare /path/to/DB.006.hare --label 0
```

The standalone tools `Ihix` and `Ihare` provide the same entry points.
Ihare's summary opens neither the numerical payload nor the model.
The metadata audit validates bound offset companions against the
manifest; it does not open or verify the numerical files. Explicit
source inspection reads the selected source from IB. Stop writers
before inspecting mutable source slots. Physical numerical rows,
populated OBN slots and live IB records are different quantities.

### Model paths

CoreQuarry looks for `.gguf` embedding models in specific locations, depending on your setup.

**System-wide on Linux**, shared across users via a dedicated group:

```bash
sudo groupadd aimodels
sudo usermod -aG aimodels <username>          # repeat per user
sudo mkdir -p /opt/models/gguf
sudo chown -R :aimodels /opt/models/gguf
sudo chmod -R 775 /opt/models/gguf
```



Group membership only takes effect after logging out and back in.

**System-wide on macOS:**

```bash
mkdir -p /Users/Shared/Models/gguf
chmod -R 775 /Users/Shared/Models/gguf
```



**Per-user, on any of the above**, if you'd rather not install system-wide: place models under `~/.ib/models/`, and CoreQuarry will find them there automatically.

### Keeping submodules current

The submodules are updated frequently. A plain `git pull` on this repository will leave them behind, so pull the latest from each submodule's `main` branch explicitly:

```bash
git submodule update --remote --merge
```

### Python Interfaces

- <https://github.com/re-Isearch/CoreQ-Python/> · This exposes indexing, search, query algebra, result sets, metadata and source evidence to Python.
- <https://github.com/re-Isearch/CoreQSchmate-Python/> · Schmate Standalone subsystem. Exposes embedding generation, persistent named indexes, sharding, kNN, radius, relative, adaptive and epsilon search, configuration, text reconstruction, deletion/undeletion and merging. 

### A smaller-footprint, lexical-only build

If you don't need semantic search, `ib` can be built entirely on its own, without Schmate, `bert.cpp`, or `ggml`, for a considerably smaller runtime footprint. See the [`ib` repository](https://github.com/re-Isearch/ib) for that build path directly.

<!-- DRAFT NOTE for Jon: CoreQuarry's own CMakeLists.txt currently exits with a fatal error if ggml isn't present, so this lightweight path only works by building ib directly rather than through CoreQuarry's own build. Worth confirming with Edward whether a lexical-only build through CoreQuarry itself is on the roadmap, since the Briefing document advertises "lexical-only: min ~8MB" as a CoreQuarry capability, not just an ib one. -->

## 🛡️ Enterprise Security & Compliance (SOC 2 / RBAC)

CoreQuarry is architected as an ultra-fast, local-first, structurally aware search kernel designed for absolute digital sovereignty. Because it compiles natively into your local environment or container architecture as a tightly scoped, self-contained binary natively inside your trusted infrastructure, it introduces no network attack vectors 

Since CoreQuarry operates completely downstream from your corporate network boundary it inherits the host environment’s existing SOC 2 compliance footprint, TLS encryption, and perimeter security controls.

Authentication and identity management are cleanly decoupled from the search kernel, allowing deployment teams to handle user-level RBAC at the upstream application or gateway layer. For granular data isolation, CoreQuarry's structural query algebra natively supports node-level projection and document visibility filters—allowing applications to index unified records while masking sensitive sub-structures dynamically at query time based on user roles.

## Learn more

- **Stop Reranking Your Way Out of a Bad Representation** by Edward C Zimmermann <https://www.youtube.com/watch?v=PzHVVSSS-Cg>
- **[Constitution](docs/CoreQuarryManifesto.pdf)**: the underlying principles behind how CoreQuarry treats data, retrieval and provenance, for anyone who wants the reasoning behind the architecture, not just the architecture.
- **[Glossary](docs/CoreQuarryGlossary.pdf)**: short, precise definitions for the terms used across these documents (artifact, essence, provenance, and so on).
- **[Briefing](docs/CoreQuarryBriefing.pdf)**: the full technical write-up covering architecture, benchmarking methodology, comparisons against other engines, and hardware notes.

## Thanks

- Through the NGI0 Commons Fund, a fund established by NLnet with financial support from the European Commission's Next Generation Internet programme, under the aegis of DG Communications Networks, Content and Technology under grant agreement No 101135429. Additional funding is made available by the Swiss State Secretariat for Education, Research and Innovation (SERI).
- Through a grant from the Bundesministerium für Forschung, Technologie und Raumfahrt (Germany), grant number 01IS22S32, exploring support for IPFS and remote indexing.
- Through OpenData CH / Mercator Foundation CH.
- Through a grant from the European Commission Coordination and Support Action (CSA) on ICT standardisation, extending support for additional post-ISO-8601:2019 features.
- Through the NGI0 Discovery Fund, a fund established by NLnet with financial support from the European Commission's Next Generation Internet programme, under the aegis of DG Communications Networks, Content and Technology, under grant agreement No 825322.
- Additional thanks to ETH Zurich SPH, who housed the ExoDao Network Association from 2022 to 2025, and to Amazon AWS, who provided a generous hosting grant.



<IMG SRC="https://nlnet.nl/image/logo_nlnet.svg" ALT="NLnet Foundation" height=100> <IMG SRC="https://nlnet.nl/logo/NGI/NGIZero-green.hex.svg" ALT="NGI0 Search" height=100> &nbsp; &nbsp; <IMG SRC="https://ngi.eu/wp-content/uploads/sites/77/2017/10/bandiera_stelle.png" ALT="EU" height=100> <IMG SRC="https://upload.wikimedia.org/wikipedia/commons/f/f3/Flag_of_Switzerland.svg" height=100>

---

## Citation
<PRE>
@misc{CoreQuarry_2026,
  author = {Edward C. Zimmermann and collaborators},
  title = {CoreQuarry: Textual Graph Engine },
  year = {2026},
  howpublished = {GitHub repository},
  url = {https://github.com/re-Isearch/CoreQuarry}
}
</PRE>


<a id="license"></a>
### License

Copyright 2026 Edward C. Zimmermann, NONMONOTONIC Networks, Munich, Germany
<http://www.nonmonotonic.net>

Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License. You may obtain a copy of the License at

<http://www.apache.org/licenses/LICENSE-2.0>

Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.

