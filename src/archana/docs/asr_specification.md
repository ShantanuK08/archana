# Archana Structured Representation (ASR) Specification

## Overview

The ASR is the central data structure of the Archana framework. Every linguistic analysis module reads from and writes to an ASR instance. The ASR is designed to be:

- **Language‑agnostic** (though tailored for Sanskrit)
- **Extensible** – third‑party packages can add annotations and relations
- **Serializable** – supports JSON, YAML, XML, and binary formats
- **Immutable by default** – to ensure data integrity across stages

## Core Models

### Document
A `Document` represents a complete text (e.g., a verse, a paragraph, or a full work). It contains:
- `id`: unique identifier
- `sentences`: list of `Sentence` objects
- `metadata`: arbitrary key‑value pairs (e.g., title, author, source)

### Sentence
A `Sentence` represents a grammatical clause. It contains:
- `id`: unique within the document
- `words`: list of `Word` objects in reading order
- `relations`: list of `Relation` objects that hold between words in this sentence
- `annotations`: list of `Annotation` objects for sentence‑level markup

### Word
A `Word` is the smallest meaningful unit. It contains:
- `text`: surface form (original script)
- `lemma`: canonical form (if known)
- `pos`: part‑of‑speech tag (using a standard tagset)
- `features`: morphological features (case, number, gender, etc.)
- `index`: position in the sentence (0‑based)
- `annotations`: list of `Annotation` objects for word‑level markup

### Relation
A `Relation` captures a directed link between two linguistic elements. It contains:
- `source_id`: ID of the source node (word or sentence)
- `target_id`: ID of the target node
- `relation_type`: e.g., `"subject"`, `"object"`, `"modifier"`, `"dependency"`
- `label`: additional human‑readable description

### Annotation
An `Annotation` attaches arbitrary metadata to a linguistic unit. It contains:
- `span`: tuple of start/end offsets (character‑based) or node IDs
- `label`: e.g., `"sandhi_split"`, `"mood"`, `"temporal"`, `"entity"`
- `value`: the actual data (string, number, boolean, or nested dict)
- `metadata`: provenance (which module created it, timestamp)

### Graph
A `Graph` is a generic directed graph that can represent dependency or semantic relations. It contains:
- `nodes`: list of node IDs (which may refer to words, sentences, or concepts)
- `edges`: list of `(source, target, relation_type)` tuples
- `properties`: per‑node or per‑edge extra attributes

## Serialization

All models support:
- `to_dict()` – recursive conversion to JSON‑compatible dicts
- `from_dict(cls, data)` – instantiate from dict
- Versioning: each serialized object includes a `"__version__"` field.

Extensions can register custom serializers for new annotation types.

## Extension Rules

Third‑party modules can:
- Register new annotation labels via the `AnnotationRegistry`
- Add custom fields to `Word`/`Sentence` using the `ExtensionField` mechanism (stored in `metadata` dictionaries)
- Define new `Relation` types without modifying core code

## Validation

- Word index must be non‑negative and unique within a sentence.
- Relation source/target IDs must exist in the same or related scope.
- Annotation span must be valid (start ≤ end) and within the text bounds.

## Future Extensions

- Support for multi‑word expressions (MWEs)
- Inter‑sentence relations
- Semantic roles and thematic grids