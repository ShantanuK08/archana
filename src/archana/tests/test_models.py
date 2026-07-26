"""
test_models.py
==============

Comprehensive pytest suite for archana.models.

Tests all public model classes, validation logic, helper methods,
UUID generation, metadata, confidence boundaries, error conditions,
object graph nesting, uniqueness, repr, equality, properties, and
immutability.
"""

import pytest
import uuid

from archana.models import (
    Metadata,
    GrammarFeature,
    MorphologyFeature,
    SemanticFeature,
    Root,
    Token,
    Word,
    Sentence,
    Document,
)
from archana.constants import GrammaticalCategory, ScriptSystem, TokenKind
from archana.exceptions import ValidationError


# ---------- Fixtures ----------

@pytest.fixture
def sample_metadata() -> Metadata:
    """A basic Metadata instance with some attributes."""
    return Metadata(source="test_corpus", attributes={"author": "test", "version": 1})


@pytest.fixture
def sample_token() -> Token:
    """A valid Token with text and kind."""
    return Token(text="गम्", kind=TokenKind.WORD, script=ScriptSystem.DEVANAGARI,
                 start=0, end=3)


@pytest.fixture
def sample_root() -> Root:
    """A valid Root with surface and gloss."""
    return Root(surface="gam", gloss="to go", script=ScriptSystem.IAST)


@pytest.fixture
def sample_word(sample_token, sample_root) -> Word:
    """A valid Word with one token and a root."""
    return Word(tokens=[sample_token], lemma="gam", category=GrammaticalCategory.VERB,
                root=sample_root)


@pytest.fixture
def sample_sentence(sample_word) -> Sentence:
    """A valid Sentence with one word and a terminator."""
    return Sentence(words=[sample_word], terminator="।")


@pytest.fixture
def sample_document(sample_sentence) -> Document:
    """A valid Document with one sentence and title."""
    return Document(sentences=[sample_sentence], title="Test Document")


# ---------- Metadata ----------

class TestMetadata:
    def test_defaults(self):
        """Metadata default values."""
        m = Metadata()
        assert m.source is None
        assert m.attributes == {}

    def test_custom_initialization(self):
        """Metadata with custom source and attributes."""
        m = Metadata(source="foo", attributes={"key": "value"})
        assert m.source == "foo"
        assert m.attributes == {"key": "value"}

    def test_with_attribute_returns_new_instance(self, sample_metadata):
        """with_attribute returns a new Metadata, does not mutate original."""
        original = sample_metadata
        new_meta = original.with_attribute("new_key", 42)
        assert new_meta is not original
        assert new_meta.source == original.source
        assert new_meta.attributes == {**original.attributes, "new_key": 42}
        # original unchanged
        assert original.attributes == {"author": "test", "version": 1}

    def test_with_attribute_overwrites_existing_key(self, sample_metadata):
        """with_attribute can overwrite an existing key."""
        new_meta = sample_metadata.with_attribute("version", 2)
        assert new_meta.attributes["version"] == 2
        assert sample_metadata.attributes["version"] == 1  # original unchanged

    def test_with_attribute_handles_nested_values(self):
        """with_attribute can store nested dictionaries."""
        m = Metadata()
        nested = {"inner": {"a": 1}}
        new_m = m.with_attribute("nested", nested)
        assert new_m.attributes["nested"] is nested  # reference kept


# ---------- GrammarFeature ----------

class TestGrammarFeature:
    def test_valid_construction(self):
        """GrammarFeature with valid confidence (None, 0.0, 1.0)."""
        f1 = GrammarFeature(category="karaka", value="karta")
        assert f1.confidence is None

        f2 = GrammarFeature(category="karaka", value="karta", confidence=0.0)
        assert f2.confidence == 0.0

        f3 = GrammarFeature(category="karaka", value="karta", confidence=1.0)
        assert f3.confidence == 1.0

    def test_confidence_invalid_less_than_zero(self):
        """ValidationError when confidence < 0."""
        with pytest.raises(ValidationError, match="GrammarFeature confidence must be within"):
            GrammarFeature(category="c", value="v", confidence=-0.1)

    def test_confidence_invalid_greater_than_one(self):
        """ValidationError when confidence > 1."""
        with pytest.raises(ValidationError, match="GrammarFeature confidence must be within"):
            GrammarFeature(category="c", value="v", confidence=1.1)

    def test_equality(self):
        """GrammarFeature equality based on fields."""
        f1 = GrammarFeature("a", "b", 0.5)
        f2 = GrammarFeature("a", "b", 0.5)
        f3 = GrammarFeature("a", "b", 0.6)
        assert f1 == f2
        assert f1 != f3

    def test_repr(self):
        """repr() contains class name and fields."""
        f = GrammarFeature("c", "v", 0.5)
        repr_str = repr(f)
        assert "GrammarFeature" in repr_str
        assert "c" in repr_str
        assert "v" in repr_str
        assert "0.5" in repr_str


# ---------- MorphologyFeature ----------

class TestMorphologyFeature:
    def test_valid_construction(self):
        f = MorphologyFeature("case", "accusative")
        assert f.confidence is None
        f2 = MorphologyFeature("case", "accusative", confidence=0.0)
        assert f2.confidence == 0.0
        f3 = MorphologyFeature("case", "accusative", confidence=1.0)
        assert f3.confidence == 1.0

    def test_confidence_invalid(self):
        with pytest.raises(ValidationError, match="MorphologyFeature confidence must be within"):
            MorphologyFeature("c", "v", confidence=-0.01)
        with pytest.raises(ValidationError, match="MorphologyFeature confidence must be within"):
            MorphologyFeature("c", "v", confidence=1.01)

    def test_equality(self):
        f1 = MorphologyFeature("a", "b")
        f2 = MorphologyFeature("a", "b")
        f3 = MorphologyFeature("a", "c")
        assert f1 == f2
        assert f1 != f3

    def test_repr(self):
        f = MorphologyFeature("case", "accusative")
        assert "MorphologyFeature" in repr(f)


# ---------- SemanticFeature ----------

class TestSemanticFeature:
    def test_valid_construction(self):
        f = SemanticFeature("sense", "id_123")
        assert f.confidence is None
        f2 = SemanticFeature("sense", "id_123", confidence=0.0)
        assert f2.confidence == 0.0
        f3 = SemanticFeature("sense", "id_123", confidence=1.0)
        assert f3.confidence == 1.0

    def test_confidence_invalid(self):
        with pytest.raises(ValidationError, match="SemanticFeature confidence must be within"):
            SemanticFeature("c", "v", confidence=-0.5)
        with pytest.raises(ValidationError, match="SemanticFeature confidence must be within"):
            SemanticFeature("c", "v", confidence=1.5)

    def test_equality(self):
        f1 = SemanticFeature("x", "y")
        f2 = SemanticFeature("x", "y")
        f3 = SemanticFeature("x", "z")
        assert f1 == f2
        assert f1 != f3

    def test_repr(self):
        f = SemanticFeature("sense", "xyz")
        assert "SemanticFeature" in repr(f)


# ---------- Root ----------

class TestRoot:
    def test_valid_root(self, sample_root):
        """Valid Root creation."""
        r = sample_root
        assert r.surface == "gam"
        assert r.gloss == "to go"
        assert r.script == ScriptSystem.IAST
        assert r.id is not None
        assert isinstance(r.id, str)
        assert len(r.id) == 32  # UUID hex length

    def test_empty_surface_raises(self):
        """Root.surface must be non-empty."""
        with pytest.raises(ValidationError, match="Root.surface must be a non-empty string"):
            Root(surface="")

    def test_default_script(self):
        """Default script is UNKNOWN."""
        r = Root(surface="root")
        assert r.script == ScriptSystem.UNKNOWN

    def test_default_metadata(self):
        """Default metadata is empty Metadata."""
        r = Root(surface="root")
        assert isinstance(r.metadata, Metadata)
        assert r.metadata.source is None
        assert r.metadata.attributes == {}

    def test_custom_metadata(self):
        """Root accepts custom Metadata."""
        m = Metadata(source="dict")
        r = Root(surface="root", metadata=m)
        assert r.metadata is m

    def test_id_generation_unique(self):
        """Each Root gets a unique id."""
        r1 = Root(surface="a")
        r2 = Root(surface="b")
        assert r1.id != r2.id

    def test_equality(self):
        """Root equality: same id and fields -> equal; different id -> not equal."""
        fixed_id = uuid.uuid4().hex
        r1 = Root(surface="gam", gloss="go", id=fixed_id)
        r2 = Root(surface="gam", gloss="go", id=fixed_id)
        r3 = Root(surface="gam", gloss="walk")
        assert r1 == r2
        assert r1 != r3

    def test_repr(self):
        r = Root("gam")
        assert "Root" in repr(r)
        assert "gam" in repr(r)


# ---------- Token ----------

class TestToken:
    def test_valid_token(self, sample_token):
        t = sample_token
        assert t.text == "गम्"
        assert t.kind == TokenKind.WORD
        assert t.script == ScriptSystem.DEVANAGARI
        assert t.start == 0
        assert t.end == 3
        assert t.id is not None
        assert len(t.id) == 32

    def test_empty_text_raises(self):
        """Token.text must not be empty."""
        with pytest.raises(ValidationError, match="Token.text must not be empty"):
            Token(text="")

    def test_start_greater_than_end_raises(self):
        """ValidationError when start > end."""
        with pytest.raises(ValidationError, match="Token.start .* must not exceed Token.end"):
            Token(text="abc", start=5, end=3)

    def test_start_end_none_allowed(self):
        """start and end can be None."""
        t = Token(text="abc", start=None, end=None)
        assert t.start is None
        assert t.end is None

    def test_default_kind_and_script(self):
        """Default kind=UNKNOWN, script=UNKNOWN."""
        t = Token(text="abc")
        assert t.kind == TokenKind.UNKNOWN
        assert t.script == ScriptSystem.UNKNOWN

    def test_default_metadata(self):
        t = Token(text="abc")
        assert isinstance(t.metadata, Metadata)

    def test_id_unique(self):
        t1 = Token(text="a")
        t2 = Token(text="b")
        assert t1.id != t2.id

    def test_equality(self):
        """Token equality: same id and fields -> equal; different id -> not equal."""
        fixed_id = uuid.uuid4().hex
        t1 = Token(text="a", start=0, id=fixed_id)
        t2 = Token(text="a", start=0, id=fixed_id)
        t3 = Token(text="a", start=1)
        assert t1 == t2
        assert t1 != t3

    def test_repr(self):
        t = Token("abc")
        assert "Token" in repr(t)
        assert "abc" in repr(t)


# ---------- Word ----------

class TestWord:
    def test_empty_tokens_raises(self):
        """Word.tokens must contain at least one Token."""
        with pytest.raises(ValidationError, match="Word.tokens must contain at least one Token"):
            Word(tokens=[])

    def test_surface_property(self, sample_token):
        """Word.surface concatenates token texts."""
        t1 = Token(text="अ")
        t2 = Token(text="ग")
        word = Word(tokens=[t1, t2])
        assert word.surface == "अग"

    def test_surface_with_single_token(self, sample_token):
        word = Word(tokens=[sample_token])
        assert word.surface == sample_token.text

    def test_default_fields(self, sample_token):
        """Default values for lemma, category, root, features."""
        word = Word(tokens=[sample_token])
        assert word.lemma is None
        assert word.category == GrammaticalCategory.UNKNOWN
        assert word.root is None
        assert word.grammar_features == []
        assert word.morphology_features == []
        assert word.semantic_features == []
        assert word.id is not None
        assert isinstance(word.metadata, Metadata)

    def test_add_grammar_feature(self, sample_word):
        """add_grammar_feature creates and appends a GrammarFeature."""
        feature = sample_word.add_grammar_feature("karaka", "karta", confidence=0.9)
        assert isinstance(feature, GrammarFeature)
        assert feature.category == "karaka"
        assert feature.value == "karta"
        assert feature.confidence == 0.9
        assert feature in sample_word.grammar_features
        assert len(sample_word.grammar_features) == 1

    def test_add_morphology_feature(self, sample_word):
        feature = sample_word.add_morphology_feature("case", "accusative", confidence=0.8)
        assert isinstance(feature, MorphologyFeature)
        assert feature.category == "case"
        assert feature.value == "accusative"
        assert feature.confidence == 0.8
        assert feature in sample_word.morphology_features

    def test_add_semantic_feature(self, sample_word):
        feature = sample_word.add_semantic_feature("sense", "id_42", confidence=0.7)
        assert isinstance(feature, SemanticFeature)
        assert feature.category == "sense"
        assert feature.value == "id_42"
        assert feature.confidence == 0.7
        assert feature in sample_word.semantic_features

    def test_id_unique(self, sample_token):
        w1 = Word(tokens=[sample_token])
        w2 = Word(tokens=[sample_token])
        assert w1.id != w2.id

    def test_equality(self, sample_token):
        """Word equality: same id and fields -> equal; different id -> not equal."""
        fixed_id = uuid.uuid4().hex
        t = sample_token  # same token object, so same id; that's fine
        w1 = Word(tokens=[t], lemma="gam", id=fixed_id)
        w2 = Word(tokens=[t], lemma="gam", id=fixed_id)
        w3 = Word(tokens=[t], lemma="gac")
        assert w1 == w2
        assert w1 != w3

    def test_repr(self, sample_token):
        w = Word(tokens=[sample_token])
        assert "Word" in repr(w)


# ---------- Sentence ----------

class TestSentence:
    def test_empty_words_raises(self):
        """Sentence.words must contain at least one Word."""
        with pytest.raises(ValidationError, match="Sentence.words must contain at least one Word"):
            Sentence(words=[])

    def test_surface_without_terminator(self, sample_word):
        """surface joins words with space, no terminator."""
        sent = Sentence(words=[sample_word, sample_word])
        assert sent.surface == f"{sample_word.surface} {sample_word.surface}"

    def test_surface_with_terminator(self, sample_word):
        sent = Sentence(words=[sample_word], terminator="।")
        assert sent.surface == f"{sample_word.surface}।"

    def test_surface_terminator_none(self, sample_word):
        sent = Sentence(words=[sample_word], terminator=None)
        assert sent.surface == sample_word.surface

    def test_default_metadata(self, sample_word):
        sent = Sentence(words=[sample_word])
        assert isinstance(sent.metadata, Metadata)
        assert sent.metadata.source is None

    def test_id_unique(self, sample_word):
        s1 = Sentence(words=[sample_word])
        s2 = Sentence(words=[sample_word])
        assert s1.id != s2.id

    def test_equality(self, sample_word):
        """Sentence equality: same id and fields -> equal; different id -> not equal."""
        fixed_id = uuid.uuid4().hex
        s1 = Sentence(words=[sample_word], terminator=".", id=fixed_id)
        s2 = Sentence(words=[sample_word], terminator=".", id=fixed_id)
        s3 = Sentence(words=[sample_word], terminator="!")
        assert s1 == s2
        assert s1 != s3

    def test_repr(self, sample_word):
        s = Sentence(words=[sample_word])
        assert "Sentence" in repr(s)


# ---------- Document ----------

class TestDocument:
    def test_empty_sentences_allowed(self):
        """Document can have empty sentences list."""
        doc = Document()
        assert doc.sentences == []
        assert doc.title is None

    def test_surface_empty(self):
        """surface of empty document is empty string."""
        doc = Document()
        assert doc.surface == ""

    def test_surface_with_sentences(self, sample_sentence):
        doc = Document(sentences=[sample_sentence])
        assert doc.surface == sample_sentence.surface

    def test_surface_multiple_sentences(self, sample_sentence, sample_word):
        s2 = Sentence(words=[sample_word])  # no terminator
        doc = Document(sentences=[sample_sentence, s2])
        expected = f"{sample_sentence.surface} {s2.surface}"
        assert doc.surface == expected

    def test_word_count_empty(self):
        doc = Document()
        assert doc.word_count == 0

    def test_word_count_with_sentences(self, sample_sentence, sample_word):
        s2 = Sentence(words=[sample_word, sample_word])  # 2 words
        doc = Document(sentences=[sample_sentence, s2])
        # sample_sentence has 1 word, s2 has 2 => total 3
        assert doc.word_count == 3

    def test_iter_words_empty(self):
        doc = Document()
        words = list(doc.iter_words())
        assert words == []

    def test_iter_words_order(self, sample_word):
        w1 = sample_word
        w2 = Word(tokens=[Token(text="second")])
        s1 = Sentence(words=[w1])
        s2 = Sentence(words=[w2])
        doc = Document(sentences=[s1, s2])
        words = list(doc.iter_words())
        assert words == [w1, w2]

    def test_default_metadata(self):
        doc = Document()
        assert isinstance(doc.metadata, Metadata)

    def test_title_and_metadata(self):
        m = Metadata(source="corpus")
        doc = Document(title="My Doc", metadata=m)
        assert doc.title == "My Doc"
        assert doc.metadata is m

    def test_id_unique(self):
        d1 = Document()
        d2 = Document()
        assert d1.id != d2.id

    def test_equality(self, sample_sentence):
        """Document equality: same id and fields -> equal; different id -> not equal."""
        fixed_id = uuid.uuid4().hex
        d1 = Document(sentences=[sample_sentence], title="T", id=fixed_id)
        d2 = Document(sentences=[sample_sentence], title="T", id=fixed_id)
        d3 = Document(sentences=[sample_sentence], title="U")
        assert d1 == d2
        assert d1 != d3

    def test_repr(self, sample_sentence):
        doc = Document(sentences=[sample_sentence])
        assert "Document" in repr(doc)


# ---------- Nested Object Graph ----------

class TestNestedGraph:
    def test_full_nesting(self):
        """Build a full graph: Document -> Sentence -> Word -> Token."""
        t1 = Token(text="अ", kind=TokenKind.WORD)
        t2 = Token(text="ग", kind=TokenKind.WORD)
        word = Word(tokens=[t1, t2], lemma="ag", category=GrammaticalCategory.UNKNOWN)
        sent = Sentence(words=[word], terminator="।")
        doc = Document(sentences=[sent], title="Test")
        # Verify reconstruction
        assert len(doc.sentences) == 1
        assert doc.sentences[0] is sent
        assert sent.words[0] is word
        assert word.tokens == [t1, t2]
        # Check surface composition
        assert doc.surface == "अग।"
        assert doc.word_count == 1
        words = list(doc.iter_words())
        assert words == [word]

    def test_multiple_tokens_per_word(self):
        """Word with multiple tokens surface concatenation."""
        t1 = Token(text="स")
        t2 = Token(text="म")
        word = Word(tokens=[t1, t2])
        assert word.surface == "सम"

    def test_deep_metadata(self):
        """Metadata at all levels."""
        meta_doc = Metadata(source="doc")
        meta_sent = Metadata(attributes={"sent": 1})
        meta_word = Metadata(source="word")
        meta_token = Metadata(attributes={"pos": 0})
        t = Token(text="x", metadata=meta_token)
        w = Word(tokens=[t], metadata=meta_word)
        s = Sentence(words=[w], metadata=meta_sent)
        d = Document(sentences=[s], metadata=meta_doc)
        assert d.metadata.source == "doc"
        assert s.metadata.attributes["sent"] == 1
        assert w.metadata.source == "word"
        assert t.metadata.attributes["pos"] == 0


# ---------- ID Uniqueness ----------

class TestIDUniqueness:
    def test_all_ids_unique_across_types(self):
        """Create many instances and check all IDs are distinct."""
        ids = set()
        # Metadata does not have id.
        roots = [Root(surface=str(i)) for i in range(5)]
        tokens = [Token(text=str(i)) for i in range(5)]
        words = [Word(tokens=[Token(text="x")]) for _ in range(5)]
        sentences = [Sentence(words=[Word(tokens=[Token(text="x")])]) for _ in range(5)]
        documents = [Document() for _ in range(5)]

        all_ids = [r.id for r in roots] + [t.id for t in tokens] + [w.id for w in words] + \
                  [s.id for s in sentences] + [d.id for d in documents]
        assert len(set(all_ids)) == len(all_ids), "Duplicate IDs found"


# ---------- Property Methods ----------

class TestProperties:
    def test_word_surface(self, sample_word):
        assert sample_word.surface == "गम्"

    def test_sentence_surface(self, sample_sentence):
        assert sample_sentence.surface == "गम्।"

    def test_document_surface(self, sample_document):
        assert sample_document.surface == "गम्।"

    def test_document_word_count(self, sample_document):
        assert sample_document.word_count == 1

    def test_document_iter_words(self, sample_document):
        words = list(sample_document.iter_words())
        assert len(words) == 1
        assert words[0] == sample_document.sentences[0].words[0]


# ---------- Metadata Immutability ----------

class TestMetadataImmutability:
    def test_with_attribute_does_not_mutate_original(self):
        m = Metadata(source="orig", attributes={"a": 1})
        m2 = m.with_attribute("b", 2)
        assert m.attributes == {"a": 1}
        assert m2.attributes == {"a": 1, "b": 2}
        # source unchanged
        assert m2.source == "orig"


# ---------- Edge Cases ----------

class TestEdgeCases:
    def test_token_with_whitespace_text(self):
        """Token text can contain spaces."""
        t = Token(text="a b")
        assert t.text == "a b"

    def test_word_with_single_token_but_empty_text(self):
        """Token with empty text is already prevented, but we can test creation."""
        with pytest.raises(ValidationError):
            Token(text="")

    def test_root_with_unicode_surface(self):
        """Root surface can contain Unicode."""
        r = Root(surface="√")
        assert r.surface == "√"

    def test_document_with_no_sentences_but_title(self):
        doc = Document(title="Empty")
        assert doc.title == "Empty"
        assert doc.surface == ""

    def test_sentence_with_terminator_only_no_spaces(self):
        """Sentence surface doesn't add space before terminator."""
        w = Word(tokens=[Token(text="abc")])
        s = Sentence(words=[w], terminator=".")
        assert s.surface == "abc."  # no space before dot

    def test_word_with_multiple_tokens_handles_empty_tokens(self):
        """Can't have empty tokens, but we can have tokens with spaces."""
        t1 = Token(text="a")
        t2 = Token(text="b")
        w = Word(tokens=[t1, t2])
        assert w.surface == "ab"


# ---------- Equality and Hashing ----------

class TestEquality:
    def test_metadata_equality(self):
        m1 = Metadata(source="s", attributes={"a": 1})
        m2 = Metadata(source="s", attributes={"a": 1})
        m3 = Metadata(source="s", attributes={"a": 2})
        assert m1 == m2
        assert m1 != m3

    def test_root_equality_with_metadata(self):
        """Root equality with same metadata and same id."""
        fixed_id = uuid.uuid4().hex
        m = Metadata(source="x")
        r1 = Root(surface="a", metadata=m, id=fixed_id)
        r2 = Root(surface="a", metadata=m, id=fixed_id)
        r3 = Root(surface="a", metadata=Metadata(source="y"))
        assert r1 == r2
        assert r1 != r3

    def test_token_equality_with_id(self):
        # ID is part of equality; two tokens with same fields but different IDs are not equal
        t1 = Token(text="a")
        t2 = Token(text="a")
        assert t1 != t2  # different ids
        # But if we manually set same id (not typical), they'd be equal
        t3 = Token(text="a", id=t1.id)
        assert t1 == t3


# ---------- repr Coverage ----------

class TestRepr:
    def test_metadata_repr(self):
        m = Metadata(source="s")
        assert "Metadata" in repr(m)
        assert "s" in repr(m)

    def test_root_repr(self):
        r = Root("root")
        assert "Root" in repr(r)

    def test_token_repr(self):
        t = Token("text")
        assert "Token" in repr(t)

    def test_word_repr(self, sample_token):
        w = Word(tokens=[sample_token])
        assert "Word" in repr(w)

    def test_sentence_repr(self, sample_word):
        s = Sentence(words=[sample_word])
        assert "Sentence" in repr(s)

    def test_document_repr(self, sample_sentence):
        d = Document(sentences=[sample_sentence])
        assert "Document" in repr(d)


# ---------- ValidationError for invalid objects (additional) ----------

class TestValidationErrorScenarios:
    def test_word_with_no_tokens_raises(self):
        with pytest.raises(ValidationError):
            Word(tokens=[])

    def test_sentence_with_no_words_raises(self):
        with pytest.raises(ValidationError):
            Sentence(words=[])

    def test_token_empty_text_raises(self):
        with pytest.raises(ValidationError):
            Token(text="")

    def test_token_start_end_invalid_raises(self):
        with pytest.raises(ValidationError):
            Token(text="abc", start=10, end=5)

    def test_root_empty_surface_raises(self):
        with pytest.raises(ValidationError):
            Root(surface="")

    def test_grammar_feature_confidence_out_of_range_raises(self):
        with pytest.raises(ValidationError):
            GrammarFeature("c", "v", confidence=2.0)

    def test_morphology_feature_confidence_out_of_range_raises(self):
        with pytest.raises(ValidationError):
            MorphologyFeature("c", "v", confidence=-0.5)

    def test_semantic_feature_confidence_out_of_range_raises(self):
        with pytest.raises(ValidationError):
            SemanticFeature("c", "v", confidence=1.5)


# ---------- Confidence boundary conditions (revisited) ----------

class TestConfidenceBoundaries:
    def test_grammar_confidence_none(self):
        f = GrammarFeature("a", "b", confidence=None)
        assert f.confidence is None

    def test_grammar_confidence_zero(self):
        f = GrammarFeature("a", "b", confidence=0.0)
        assert f.confidence == 0.0

    def test_grammar_confidence_one(self):
        f = GrammarFeature("a", "b", confidence=1.0)
        assert f.confidence == 1.0

    # Similar for Morphology and Semantic tested earlier, but ensure boundary values pass.

    def test_morphology_boundaries(self):
        for conf in (None, 0.0, 1.0):
            f = MorphologyFeature("c", "v", confidence=conf)
            assert f.confidence == conf

    def test_semantic_boundaries(self):
        for conf in (None, 0.0, 1.0):
            f = SemanticFeature("c", "v", confidence=conf)
            assert f.confidence == conf