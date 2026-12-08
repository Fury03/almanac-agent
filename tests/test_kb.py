from almanac.kb import Document, chunk_document, chunk_words, parse_front_matter


def words(n):
    return [f"w{i}" for i in range(n)]


def test_short_text_is_one_chunk():
    assert chunk_words(words(120), 300, 50) == [(0, words(120))]


def test_windows_overlap_and_cover_everything():
    w = words(1000)
    windows = chunk_words(w, 300, 50)
    starts = [s for s, _ in windows]
    assert starts[:3] == [0, 250, 500]
    for (s1, c1), (s2, _) in zip(windows, windows[1:]):
        assert s1 + len(c1) - s2 == 50  # exactly `overlap` words shared
    covered = set()
    for s, c in windows:
        covered.update(range(s, s + len(c)))
    assert covered == set(range(1000))


def test_tiny_tail_is_merged():
    # 560 words: the 3rd window would add only 10 new words, so it is merged.
    windows = chunk_words(words(560), 300, 50)
    assert len(windows) == 2
    assert windows[-1][1][-1] == "w559"


def test_fits_shrinks_windows():
    fits = lambda window: len(window) <= 200  # pretend the model takes 200 "tokens"
    windows = chunk_words(words(1000), 300, 50, fits)
    assert all(len(c) <= 200 for _, c in windows)
    assert windows[-1][1][-1] == "w999"


def test_front_matter():
    meta, body = parse_front_matter("---\ntitle: Beta\nsource: https://x\n---\n\nBody text")
    assert meta == {"title": "Beta", "source": "https://x"}
    assert body.strip() == "Body text"


def test_chunk_ids():
    doc = Document("doc", "Doc", "src", "lic", " ".join(words(700)))
    chunks = chunk_document(doc, 300, 50)
    assert [c.chunk_id for c in chunks] == ["doc#0", "doc#1", "doc#2"]
