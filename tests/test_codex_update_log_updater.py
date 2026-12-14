import importlib.util
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
UPDATER_PATH = ROOT / "scripts" / "update_codex_update_log.py"


def _load_updater():
    spec = importlib.util.spec_from_file_location("codex_update_log_updater", UPDATER_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SOURCE_CURRENT = """# What's new

This weekly digest highlights ChatGPT and Codex features that can change how you work.

## August 17-21, 2026

### Share and continue Codex work

- **Shared thread snapshots:** [Share a read-only snapshot](https://learn.chatgpt.com/docs/use-chatgpt#share-a-read-only-snapshot-of-a-codex-thread) from the desktop app.
- **Unified pinned threads:** Keep pinned Codex chats in sync between desktop and iOS.

## August 10-14, 2026

### Earlier update

- **Import:** Bring existing setup into Codex.
"""

SOURCE_NEXT = """# What's new

This weekly digest highlights ChatGPT and Codex features that can change how you work.

## August 24-28, 2026

### Guide work from anywhere

- **Remote review:** [Review a Codex task from your phone](https://learn.chatgpt.com/docs/remote) and send follow-up instructions.
- **Safer sharing:** [Review shared content](https://learn.chatgpt.com/docs/use-chatgpt) before publishing a thread snapshot.

## August 17-21, 2026

### Share and continue Codex work

- **Shared thread snapshots:** [Share a read-only snapshot](https://learn.chatgpt.com/docs/use-chatgpt) from the desktop app.
"""

SOURCE_MISSED_WEEKS = """# What's new

This weekly digest highlights ChatGPT and Codex features that can change how you work.

## September 7-11, 2026

### Review Codex work remotely

- **Remote review:** [Review a Codex task from your phone](https://learn.chatgpt.com/docs/remote) and send follow-up instructions.
- **Safer sharing:** [Review shared content](https://learn.chatgpt.com/docs/use-chatgpt) before publishing a thread snapshot.

## August 24-28, 2026

### Guide Codex work from anywhere

- **Remote review:** [Review a Codex task from your phone](https://learn.chatgpt.com/docs/remote) and send follow-up instructions.
- **Safer sharing:** [Review shared content](https://learn.chatgpt.com/docs/use-chatgpt) before publishing a thread snapshot.

## August 17-21, 2026

### Share and continue Codex work

- **Shared thread snapshots:** [Share a read-only snapshot](https://learn.chatgpt.com/docs/use-chatgpt) from the desktop app.
"""

SOURCE_ROLLBACK = """# What's new

This weekly digest highlights ChatGPT and Codex features that can change how you work.

## August 10-14, 2026

### Earlier Codex work

- **Import:** [Bring existing setup into Codex](https://learn.chatgpt.com/docs/import) and continue the work with a reviewed configuration.
"""

CLI_RELEASE_CURRENT = """## Latest stable Codex CLI release

- **Codex CLI 0.149.0:** [Open the official release](https://github.com/openai/codex/releases/tag/rust-v0.149.0).
- Added `codex agents`, `codex queue`, and expanded `codex doctor` diagnostics for practical task management.
"""

CLI_DOCTOR_EVIDENCE = (
    "Added `codex agents`, `codex queue`, and expanded `codex doctor` "
    "diagnostics for practical task management."
)

CLI_RELEASE_NEXT = """## Latest stable Codex CLI release

- **Codex CLI 0.150.0:** [Open the official release](https://github.com/openai/codex/releases/tag/rust-v0.150.0).
- Added safer remote review and clearer diagnostics for practical Codex task management.
"""


def article_for(
    source_text: str,
    *,
    supplemental_source: str = "",
    supplemental_id: str = "",
) -> str:
    updater = _load_updater()
    period, block = updater.extract_latest_digest(source_text)
    combined = updater.combine_source_block(block, supplemental_source)
    fingerprint = updater.digest_fingerprint(combined)
    release_meta = f'\nsource_release_tag: "{supplemental_id}"' if supplemental_id else ""
    return f'''---
title: "Codexアップデート｜新機能とすぐ使える使い方【常時更新】"
date: "2026-08-21"
date_modified: "2026-08-21"
content_series: codex-update-log
source_period: "{period}"
source_fingerprint: "{fingerprint}"{release_meta}
image: "/img/blog-codex-update-log-hero-20260821.webp"
image_alt: "Codexの更新を仕事へつなぐ知的な観測装置"
hero_image: true
---

<!-- CODEX_UPDATE_CURRENT:BEGIN -->
<!-- source-fingerprint: {fingerprint} -->
Codexアップデートで、共有と並行作業が使いやすくなりました。

## 1. 作業内容を安全に共有

読み取り専用リンクで共有できます。

**使い方：** スレッドの共有を選びます。

**利用例：** 公開前に担当者へ確認してもらう。
<!-- CODEX_UPDATE_CURRENT:END -->

## 過去のアップデート要約

<!-- CODEX_UPDATE_ARCHIVE:BEGIN -->
<!-- source-fingerprint: seed-cli-0.148.0 -->
### 2026年8月18日｜CLI 0.148.0

会話の出力と分岐に対応し、長い作業を再利用しやすくなりました。
<!-- CODEX_UPDATE_ARCHIVE:END -->
'''


def next_editorial() -> dict:
    return {
        "hook": "Codexアップデートで、外出先からも作業を確認して続きを頼めるようになりました。",
        "summary": [
            "スマートフォンから進行中の作業を確認できます。",
            "共有前の確認手順も分かりやすくなりました。",
        ],
        "features": [
            {
                "title": "外出先から作業を確認",
                "what_changed": "進行中のCodexタスクをスマートフォンから確認できます。",
                "how_to": "Codex Remoteを開き、対象タスクを選びます。",
                "commands": [],
                "usage_story": {
                    "scene": "移動中にサイト修正の進み具合を確認したい。",
                    "action": "スマートフォンで対象タスクを開き、内容を確認する。",
                },
                "availability": "利用できる端末やプランは公式案内を確認してください。",
                "source_scope": "weekly",
                "source_evidence": "Review a Codex task from your phone",
                "source_url": "https://learn.chatgpt.com/docs/remote",
            },
            {
                "title": "共有前に内容を確認",
                "what_changed": "共有するスレッドの確認手順が整理されました。",
                "how_to": "共有画面で機密情報やファイルパスを見直します。",
                "commands": [],
                "usage_story": {
                    "scene": "学校や施設の担当者へ、公開前の作業内容を見せたい。",
                    "action": "共有画面で機密情報を見直してから共有する。",
                },
                "availability": "共有範囲はアカウント種別で異なります。",
                "source_scope": "weekly",
                "source_evidence": "Review shared content",
                "source_url": "https://learn.chatgpt.com/docs/use-chatgpt",
            },
        ],
        "other_updates": [],
        "previous_archive": {
            "title": "2026年8月21日｜共有と並行作業",
            "summary": "読み取り専用共有と複数作業の管理が加わり、確認と追加指示がしやすくなりました。",
        },
    }


def doctor_editorial(
    *,
    command: str = "codex doctor",
) -> dict:
    editorial = next_editorial()
    editorial["features"] = [
        {
            "title": "不具合の状態を診断",
            "what_changed": "Codexの設定や接続状態をまとめて確認できます。",
            "how_to": "困った時にターミナルでcodex doctorを実行します。",
            "commands": [command],
            "usage_story": {
                "scene": "学校のネットワークでCodexへ接続できず、原因を伝えにくい。",
                "action": "担当者がcodex doctorを実行し、診断項目を確認する。",
            },
            "availability": "Codex CLI 0.149.0以降が対象です。",
            "source_scope": "cli_release",
            "source_evidence": CLI_DOCTOR_EVIDENCE,
            "source_url": "https://github.com/openai/codex/releases/tag/rust-v0.149.0",
        }
    ]
    editorial["previous_archive"] = None
    return editorial


class FakeResponse:
    def __init__(
        self,
        body: bytes,
        *,
        url: str = "https://learn.chatgpt.com/docs/whats-new.md",
        content_type: str = "text/markdown; charset=utf-8",
        status_code: int = 200,
    ) -> None:
        self.body = body
        self.url = url
        self.headers = {"Content-Type": content_type}
        self.status_code = status_code

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def raise_for_status(self) -> None:
        return None

    def iter_content(self, chunk_size: int):
        for index in range(0, len(self.body), chunk_size):
            yield self.body[index : index + chunk_size]


DETAIL_URL = "https://learn.chatgpt.com/docs/whats-new/gpt-63-astra.md"
DETAIL_EVIDENCE = "Astra is available in Codex and can inspect audio and video while checking the work it builds."
DETAIL_SOURCE = "# Astra\n\nDecember 11, 2026\n\n## Coding and design\n\n" + DETAIL_EVIDENCE + "\n\n## Work review\n\nRead the [model guide](https://learn.chatgpt.com/docs/models) before choosing a model.\n"
LINKED_TEASER = "# What's new\n\n## [December 11, 2026](https://learn.chatgpt.com/docs/whats-new/gpt-63-astra)\n\nAstra improves coding and design.\n\n" + SOURCE_CURRENT[SOURCE_CURRENT.index("## August"):]


class LinkedUpdateSourceTest(unittest.TestCase):
    def setUp(self):
        self.updater = _load_updater()
        self.calls = []

    def requester(self, url, **kwargs):
        self.calls.append(url)
        return FakeResponse((LINKED_TEASER if url == self.updater.SOURCE_URL else DETAIL_SOURCE).encode(), url=url)

    def test_verified_fetch_resolves_teaser_and_keeps_old_digest_exact(self):
        enriched = self.updater.fetch_source(requester=self.requester)
        self.assertEqual(self.calls, [self.updater.SOURCE_URL, DETAIL_URL])
        latest, period, block = self.updater.extract_weekly_digests(enriched)[0]
        self.assertEqual(period, "December 11, 2026")
        self.assertEqual(latest, date(2026, 12, 11))
        self.assertIn(DETAIL_EVIDENCE, block)
        self.assertIn(DETAIL_URL, self.updater._official_markdown_urls(block))
        self.assertIn("#### Work review", block)
        self.assertNotIn("Shared thread snapshots", block)
        self.assertEqual(self.updater.extract_weekly_digests(enriched)[1:], self.updater.extract_weekly_digests(SOURCE_CURRENT))
        self.assertEqual(self.updater.resolve_linked_updates(enriched, requester=lambda *_a, **_k: self.fail("already resolved")), enriched)

    def test_unrelated_detail_does_not_create_codex_period(self):
        detail = DETAIL_SOURCE.replace(DETAIL_EVIDENCE, "Astra improves image editing and writing.")
        result = self.updater.resolve_linked_updates(LINKED_TEASER, requester=lambda url, **kw: FakeResponse(detail.encode(), url=url))
        self.assertEqual(result, LINKED_TEASER)
        self.assertEqual(self.updater.extract_latest_digest(result)[0], "August 17-21, 2026")

    def test_untrusted_or_invalid_heading_never_fetches_detail(self):
        for source in (LINKED_TEASER.replace("learn.chatgpt.com/docs/whats-new/gpt-63-astra", "example.com/untrusted"), LINKED_TEASER.replace("December 11, 2026", "February 30, 2026"), LINKED_TEASER.replace("December 11, 2026", "DevDay 2026")):
            with self.subTest(source=source):
                self.assertEqual(self.updater.resolve_linked_updates(source, requester=lambda *_a, **_k: self.fail("invalid link fetched")), source)

    def test_unavailable_mismatched_date_or_incomplete_detail_fails_closed(self):
        for detail in (DETAIL_SOURCE.replace("December 11, 2026", "December 10, 2026"), DETAIL_SOURCE.replace("# Astra", "Astra"), "# Astra\n\nDecember 11, 2026\n\nCodex update."):
            with self.subTest(detail=detail), self.assertRaises(ValueError):
                self.updater.resolve_linked_updates(LINKED_TEASER, requester=lambda url, **kw: FakeResponse(detail.encode(), url=url))
        def unavailable(*args, **kwargs):
            raise TimeoutError("official detail unavailable")
        with self.assertRaises(TimeoutError):
            self.updater.resolve_linked_updates(LINKED_TEASER, requester=unavailable)

    def test_detail_type_size_and_exact_redirect_url_are_verified(self):
        for options in ({"content_type": "text/html"}, {"url": "https://example.com/"}, {"url": "https://learn.chatgpt.com/docs/whats-new/another.md"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.updater.resolve_linked_updates(LINKED_TEASER, requester=lambda url, **kw: FakeResponse(DETAIL_SOURCE.encode(), **({"url": url} | options)))
        with self.assertRaises(ValueError):
            self.updater.resolve_linked_updates(LINKED_TEASER, requester=lambda url, **kw: FakeResponse(b'x' * (self.updater.MAX_SOURCE_BYTES + 1), url=url))

    def test_only_new_unknown_sections_are_resolved_by_default(self):
        old_teaser = LINKED_TEASER.replace("December 11, 2026", "August 1, 2026")
        self.assertEqual(self.updater.resolve_linked_updates(old_teaser, requester=lambda *_a, **_k: self.fail("old teaser fetched")), old_teaser)
        self.assertEqual(self.updater.fetch_source(requester=self.requester, resolve_links=False), LINKED_TEASER)
        self.assertEqual(self.calls, [self.updater.SOURCE_URL])

    def test_published_detail_period_is_retained_after_newer_inline_update(self):
        newer = SOURCE_NEXT.replace("August 24-28, 2026", "December 18, 2026").split("## August 17", 1)[0]
        source = newer + LINKED_TEASER.split("# What's new", 1)[1]
        enriched = self.updater.resolve_linked_updates(source, requester=self.requester, since_period="December 11, 2026")
        self.assertEqual([period for _, period, _ in self.updater.extract_weekly_digests(enriched)][:2], ["December 18, 2026", "December 11, 2026"])
        self.assertEqual(self.calls, [DETAIL_URL])

    def test_cli_live_fetch_passes_stored_period_and_saved_source_stays_offline(self):
        enriched = self.updater.resolve_linked_updates(LINKED_TEASER, requester=self.requester)
        editorial = next_editorial()
        editorial['features'] = editorial['features'][:1]
        editorial['features'][0]['source_evidence'] = DETAIL_EVIDENCE
        editorial['features'][0]['source_url'] = DETAIL_URL
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            article = root / 'article.md'
            editor = root / 'editor.json'
            source = root / 'source.md'
            release = root / 'release.md'
            editor.write_text(json.dumps(editorial), encoding='utf-8')
            source.write_text(enriched, encoding='utf-8')
            release.write_text(CLI_RELEASE_CURRENT, encoding='utf-8')
            for offline in (False, True):
                article.write_text(article_for(SOURCE_CURRENT), encoding='utf-8')
                args = ['--article', str(article), '--editorial-file', str(editor), '--today', '2026-12-13']
                args += ['--source-file', str(source)] if offline else ['--release-file', str(release), '--release-tag', 'rust-v0.149.0']
                with self.subTest(offline=offline), patch.object(self.updater, 'fetch_source', return_value=enriched) as fetch:
                    self.assertEqual(self.updater.main(args), 0)
                    if offline:
                        fetch.assert_not_called()
                    else:
                        fetch.assert_called_once_with(since_period='August 17-21, 2026')

    def test_detail_fetch_limit_is_fail_closed(self):
        with patch.object(self.updater, 'MAX_LINKED_UPDATES', 0), self.assertRaises(ValueError):
            self.updater.resolve_linked_updates(LINKED_TEASER, requester=lambda *_a, **_k: self.fail('limit exceeded'))

    def test_detail_evidence_and_source_url_still_gate_article_update(self):
        enriched = self.updater.resolve_linked_updates(LINKED_TEASER, requester=self.requester)
        editorial = next_editorial()
        editorial['features'] = editorial['features'][:1]
        editorial['features'][0]['source_evidence'] = DETAIL_EVIDENCE
        editorial['features'][0]['source_url'] = DETAIL_URL
        with tempfile.TemporaryDirectory() as directory:
            article = Path(directory) / 'article.md'
            article.write_text(article_for(SOURCE_CURRENT), encoding='utf-8')
            original = article.read_bytes()
            for field, invalid in (('source_evidence', 'This unsupported evidence must never be published.'), ('source_url', 'https://learn.chatgpt.com/docs/unlinked')):
                bad = json.loads(json.dumps(editorial)); bad['features'][0][field] = invalid
                with self.subTest(field=field), self.assertRaises(ValueError):
                    self.updater.update_article(article, enriched, lambda *_: bad, today=date(2026, 12, 13))
                self.assertEqual(article.read_bytes(), original)
            self.assertTrue(self.updater.update_article(article, enriched, lambda *_: editorial, today=date(2026, 12, 13)))
            updated = article.read_bytes()
            self.assertFalse(self.updater.update_article(article, enriched, lambda *_: self.fail('duplicate update'), today=date(2026, 12, 14)))
            self.assertEqual(article.read_bytes(), updated)
            _, meta, body = self.updater._split_article(updated.decode())
            self.assertEqual(meta['date'], '2026-08-21')
            self.assertEqual(meta['source_period'], 'December 11, 2026')
            archive = self.updater._marked_section(body, self.updater.ARCHIVE_BEGIN, self.updater.ARCHIVE_END)
            old_fp = self.updater.digest_fingerprint(self.updater.extract_latest_digest(SOURCE_CURRENT)[1])
            self.assertEqual(archive.count(old_fp), 1)



class LinkedSubheadingSourceTest(unittest.TestCase):
    URL = "https://learn.chatgpt.com/docs/whats-new/chat-and-work.md"
    OTHER = "https://learn.chatgpt.com/docs/whats-new/another-update.md"
    EVIDENCE = "ChatGPT and Codex share a usage allowance for eligible accounts, and users can inspect their remaining allowance in Settings."
    OTHER_EVIDENCE = "Codex can show a second verified change described in another official article published on the same date."

    def setUp(self):
        self.updater = _load_updater()
        self.calls = []
        self.detail = '# Chat and Work\n\nDecember 14, 2026\n\n' + self.EVIDENCE + '\n\n## Settings\nRead the official settings before choosing how to continue.\n'
        self.source = "# What's new\n\n## December 14, 2026\n\n### Control a computer by voice\nRead [this guide](https://learn.chatgpt.com/docs/features/skydive).\n\n### [Chat and Work](https://learn.chatgpt.com/docs/whats-new/chat-and-work)\n\nConversations are in one place.\n\n" + SOURCE_CURRENT[SOURCE_CURRENT.index('## August'):]

    def fetch(self, url, **kwargs):
        self.calls.append(url)
        return FakeResponse(self.detail.encode(), url=url)

    def test_plain_date_linked_subheading_resolves_once_and_preserves_old_period(self):
        resolved = self.updater.resolve_linked_updates(self.source, requester=self.fetch)
        period, block = self.updater.extract_latest_digest(resolved)
        self.assertEqual(period, 'December 14, 2026')
        self.assertEqual(self.calls, [self.URL])
        self.assertIn(self.EVIDENCE, block)
        self.assertIn('#### Settings', block)
        self.assertEqual(self.updater.extract_weekly_digests(resolved)[1:], self.updater.extract_weekly_digests(SOURCE_CURRENT))
        self.assertEqual(self.updater.resolve_linked_updates(resolved, requester=lambda *_a, **_k: self.fail('already resolved')), resolved)

    def test_duplicate_subheading_and_markdown_alias_are_fetched_once(self):
        duplicate = '### [Same update](' + self.URL + ')\n\n'
        source = self.source.replace('Conversations are in one place.', duplicate)
        resolved = self.updater.resolve_linked_updates(source, requester=self.fetch)
        self.assertEqual(self.calls, [self.URL])
        self.assertEqual(resolved.count(self.EVIDENCE), 1)
        self.assertEqual(resolved.count('[Official update detail]'), 1)

    def test_other_links_deeper_headings_and_invalid_dates_are_not_candidates(self):
        replacements = [
            '#### [Chat and Work](https://learn.chatgpt.com/docs/whats-new/chat-and-work)',
            '[Chat and Work](https://learn.chatgpt.com/docs/whats-new/chat-and-work)',
            '### [Chat and Work](https://example.com/docs/whats-new/chat-and-work)',
            '### [Chat and Work](https://learn.chatgpt.com/docs/features/chat-and-work)',
        ]
        original = '### [Chat and Work](https://learn.chatgpt.com/docs/whats-new/chat-and-work)'
        sources = [self.source.replace(original, value) for value in replacements]
        sources.append(self.source.replace('December 14, 2026', 'February 30, 2026'))
        for source in sources:
            with self.subTest(source=source):
                self.assertEqual(self.updater.resolve_linked_updates(source, requester=lambda *_a, **_k: self.fail('untrusted candidate')), source)

    def test_multiple_same_date_details_are_all_validated_and_keep_evidence_order(self):
        source = self.source.replace('Conversations are in one place.', '### [Another update](' + self.OTHER + ')')
        second = '# Another update\n\nDecember 14, 2026\n\n' + self.OTHER_EVIDENCE + '\nRead the official guidance before using this feature.\n'
        def fetch(url, **kwargs):
            self.calls.append(url)
            return FakeResponse((second if url == self.OTHER else self.detail).encode(), url=url)
        resolved = self.updater.resolve_linked_updates(source, requester=fetch)
        self.assertEqual(self.calls, [self.URL, self.OTHER])
        periods = self.updater.extract_weekly_digests(resolved)
        self.assertEqual(len(periods), 2)
        self.assertLess(periods[0][2].index(self.EVIDENCE), periods[0][2].index(self.OTHER_EVIDENCE))
        second = second.replace('December 14, 2026', 'December 13, 2026')
        with self.assertRaisesRegex(ValueError, '日付'):
            self.updater.resolve_linked_updates(source, requester=fetch)

    def test_unrelated_detail_cannot_supply_codex_evidence(self):
        unrelated = '# Another update\n\nNavigation: Codex\n\nDecember 14, 2026\n\nThis unrelated update improves picture editing and general conversation.\n'
        source = self.source.replace('Conversations are in one place.', '### [Another update](' + self.OTHER + ')')
        def fetch(url, **kwargs):
            return FakeResponse((unrelated if url == self.OTHER else self.detail).encode(), url=url)
        resolved = self.updater.resolve_linked_updates(source, requester=fetch)
        block = self.updater.extract_latest_digest(resolved)[1]
        self.assertNotIn('This unrelated update', block)
        with self.assertRaises(ValueError):
            self.updater._validate_source_evidence('This unrelated update improves picture editing', block, 'source_evidence')

    def test_existing_inline_codex_proof_does_not_trigger_new_fetches(self):
        source = self.source.replace('Conversations are in one place.', self.EVIDENCE)
        self.assertEqual(self.updater.resolve_linked_updates(source, requester=lambda *_a, **_k: self.fail('known digest')), source)


class CodexUpdateLogUpdaterTest(unittest.TestCase):
    def test_linked_week_heading_is_newer_than_plain_week(self):
        updater = _load_updater()
        source = "# What's new\n\n## [DevDay 2026](https://learn.chatgpt.com/docs/whats-new/devday-2026)\n\nOverview\n\n"
        source += "## [September 28–October 2, 2026](https://learn.chatgpt.com/docs/whats-new/september-28-october-2-2026)\n\n"
        source += "### Codex Cloud environments\n\nPrepare reusable isolated workspaces for Codex tasks. Read the [official guide](https://learn.chatgpt.com/docs/environments/cloud-environments).\n\n"
        source += "## September 21–25, 2026\n\n### Codex models\n\nChoose models for everyday coding and repeatable tasks. Read the [official model guide](https://learn.chatgpt.com/docs/models).\n"
        period, block = updater.extract_latest_digest(source)
        self.assertEqual(period, "September 28–October 2, 2026")
        self.assertIn("Codex Cloud environments", block)
        self.assertNotIn("Codex models", block)

    def test_single_date_codex_release_is_newer_than_weekly_digest(self) -> None:
        updater = _load_updater()
        for heading in [
            "November 17, 2026",
            "[November 17, 2026](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol)",
        ]:
            with self.subTest(heading=heading):
                source = "# What's new\n\n## " + heading + "\n\n"
                source += "GPT-6.2 Astra and Sol launch in ChatGPT Work, Codex, and the API. "
                source += "[Read the full update](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol).\n\n"
                source += SOURCE_CURRENT.split("# What's new", 1)[1]
                period, block = updater.extract_latest_digest(source)
                self.assertEqual(period, "November 17, 2026")
                self.assertEqual(updater.parse_period_end(period), date(2026, 11, 17))
                self.assertIn("GPT-6.2", block)
                self.assertNotIn("Shared thread snapshots", block)

    def test_single_date_keeps_invalid_date_and_non_codex_sections_out(self) -> None:
        updater = _load_updater()
        with self.assertRaises(ValueError):
            updater.parse_period_end("February 30, 2026")
        prefix = "# What's new\n\n## November 18, 2026\n\n"
        prefix += "Tell your dot how to respond and update your instructions. "
        prefix += "[Read the guide](https://learn.chatgpt.com/docs/dots/controls) for more details.\n\n"
        source = prefix + SOURCE_CURRENT[SOURCE_CURRENT.index("## August"): ]
        self.assertEqual(updater.extract_latest_digest(source)[0], "August 17-21, 2026")

    def test_single_date_update_archives_once_and_rejects_rollback(self) -> None:
        updater = _load_updater()
        source = SOURCE_NEXT.replace("August 24-28, 2026", "August 31, 2026")
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(article_for(SOURCE_CURRENT), encoding="utf-8")
            previous_fingerprint = updater.digest_fingerprint(updater.extract_latest_digest(SOURCE_CURRENT)[1])
            changed = updater.update_article(
                article_path, source, lambda *_: next_editorial(), today=date(2026, 9, 1)
            )
            self.assertTrue(changed)
            updated = article_path.read_bytes()
            _frontmatter, meta, body = updater._split_article(updated.decode("utf-8"))
            self.assertEqual(meta["source_period"], "August 31, 2026")
            self.assertEqual(meta["date"], "2026-08-21")
            archive = updater._marked_section(body, updater.ARCHIVE_BEGIN, updater.ARCHIVE_END)
            self.assertEqual(archive.count(previous_fingerprint), 1)
            self.assertFalse(updater.update_article(
                article_path, source, lambda *_: self.fail("unchanged source must skip editor"),
                today=date(2026, 9, 2),
            ))
            self.assertEqual(article_path.read_bytes(), updated)
            with self.assertRaisesRegex(ValueError, "巻き戻し"):
                updater.update_article(
                    article_path, SOURCE_CURRENT, lambda *_: self.fail("rollback must skip editor"),
                    today=date(2026, 9, 2),
                )
            self.assertEqual(article_path.read_bytes(), updated)

    def test_simple_title_precedes_command_and_story_is_merged_into_plain_explanation(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()

        clean = updater.validate_editorial(editorial, source_block, require_archive=False)
        rendered = updater.render_current("August 17-21, 2026", "f" * 64, clean)

        self.assertIn(
            '<span class="visually-hidden">1. </span>不具合の状態を診断'
            '<span class="codex-feature-command"><code>codex doctor</code></span>',
            rendered,
        )
        self.assertNotIn('class="codex-command-callout"', rendered)
        self.assertNotIn('class="codex-use-story"', rendered)
        self.assertNotIn("**使い方：**", rendered)
        self.assertIn(
            "Codexの設定や接続状態をまとめて確認できます。たとえば、"
            "学校のネットワークでCodexへ接続できず、原因を伝えにくい。"
            "担当者がcodex doctorを実行し、診断項目を確認する。"
            "「codex doctor」がOpenAI公式情報に掲載されていることを確認できます。",
            rendered,
        )

    def test_other_updates_continue_numbering_in_the_same_card_format(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()
        editorial["other_updates"] = [
            {
                **editorial["features"][0],
                "title": "その他の接続診断",
            }
        ]

        clean = updater.validate_editorial(editorial, source_block, require_archive=False)
        rendered = updater.render_current("August 17-21, 2026", "f" * 64, clean)

        self.assertIn('<p class="codex-update-guide__eyebrow">その他の更新</p>', rendered)
        self.assertIn(
            '<span class="visually-hidden">2. </span>その他の接続診断'
            '<span class="codex-feature-command"><code>codex doctor</code></span>',
            rendered,
        )
        self.assertNotIn("## その他の更新", rendered)

    def test_commandless_other_update_uses_the_same_numbered_card_title(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()
        editorial["other_updates"] = [
            {
                **editorial["features"][0],
                "title": "その他の画面改善",
                "commands": [],
            }
        ]

        clean = updater.validate_editorial(editorial, source_block, require_archive=False)
        rendered = updater.render_current("August 17-21, 2026", "f" * 64, clean)

        self.assertIn(
            '<span class="visually-hidden">2. </span>その他の画面改善</h2>',
            rendered,
        )
        self.assertNotIn("## その他の更新", rendered)

    def test_command_and_commandless_updates_share_the_same_card_component(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()
        editorial["other_updates"] = [
            {
                **editorial["features"][0],
                "title": "その他の画面改善",
                "commands": [],
            }
        ]

        clean = updater.validate_editorial(editorial, source_block, require_archive=False)
        rendered = updater.render_current("August 17-21, 2026", "f" * 64, clean)

        self.assertEqual(2, rendered.count('class="codex-feature-card update-card"'))
        self.assertIn('data-update-index="1"', rendered)
        self.assertIn('data-update-index="2"', rendered)
        self.assertIn('<p class="update-card__eyebrow">CODEX</p>', rendered)
        self.assertIn('<p class="update-card__eyebrow">CODEX · その他</p>', rendered)
        self.assertIn(
            '<h2 id="codex-feature-1-title" class="codex-feature-title">'
            '<span class="visually-hidden">1. </span>不具合の状態を診断'
            '<span class="codex-feature-command"><code>codex doctor</code></span></h2>',
            rendered,
        )
        self.assertIn(
            '<h2 id="codex-feature-2-title" class="codex-feature-title">'
            '<span class="visually-hidden">2. </span>その他の画面改善</h2>',
            rendered,
        )

    def test_ungrounded_command_is_rejected_even_when_feature_evidence_is_valid(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial(command="codex delete-all")

        with self.assertRaises(ValueError):
            updater.validate_editorial(editorial, source_block, require_archive=False)

    def test_command_prefix_is_not_accepted_as_an_exact_official_command(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)

        with self.assertRaises(ValueError):
            updater.validate_editorial(
                doctor_editorial(command="codex do"),
                source_block,
                require_archive=False,
            )

    def test_editorial_cannot_supply_free_form_story_confirmation_fields(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        extras = (
            ("confirmation", "導入後は売上が2倍になります。"),
            ("confirmation_evidence", "This invented evidence is not official."),
        )

        for field, value in extras:
            with self.subTest(field=field):
                editorial = doctor_editorial()
                editorial["features"][0]["usage_story"][field] = value
                with self.assertRaises(ValueError):
                    updater.validate_editorial(editorial, source_block, require_archive=False)

    def test_story_confirmation_is_derived_instead_of_trusting_editorial_outcome_text(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()

        clean = updater.validate_editorial(editorial, source_block, require_archive=False)
        rendered = updater.render_current("August 17-21, 2026", "f" * 64, clean)

        self.assertIn(
            "「codex doctor」がOpenAI公式情報に掲載されていることを確認できます。",
            rendered,
        )

    def test_unlisted_command_mentions_in_visible_prose_are_rejected(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        cases = (
            ("how_to", "ターミナルでcodex delete-allを実行します。"),
            ("usage_story.action", "担当者がcodex delete-allを実行します。"),
        )

        for field, value in cases:
            with self.subTest(field=field):
                editorial = doctor_editorial()
                if field == "how_to":
                    editorial["features"][0]["how_to"] = value
                else:
                    editorial["features"][0]["usage_story"]["action"] = value
                with self.assertRaises(ValueError):
                    updater.validate_editorial(editorial, source_block, require_archive=False)

    def test_incomplete_usage_story_is_rejected(self) -> None:
        updater = _load_updater()
        source_block = updater.combine_source_block(SOURCE_CURRENT, CLI_RELEASE_CURRENT)
        editorial = doctor_editorial()
        del editorial["features"][0]["usage_story"]["action"]

        with self.assertRaises(ValueError):
            updater.validate_editorial(editorial, source_block, require_archive=False)

    def test_japan_today_does_not_depend_on_system_timezone_data(self) -> None:
        updater = _load_updater()

        self.assertEqual(updater.JAPAN_TIMEZONE.utcoffset(None), timedelta(hours=9))
        self.assertEqual(
            updater._japan_today(datetime(2026, 8, 20, 15, 30, tzinfo=timezone.utc)),
            date(2026, 8, 21),
        )

    def test_extracts_only_the_latest_weekly_digest(self) -> None:
        updater = _load_updater()

        period, block = updater.extract_latest_digest(SOURCE_CURRENT)

        self.assertEqual(period, "August 17-21, 2026")
        self.assertEqual(updater.parse_period_end(period), date(2026, 8, 21))
        self.assertIn("Shared thread snapshots", block)
        self.assertNotIn("Earlier update", block)

    def test_parses_weekly_periods_that_cross_new_year(self) -> None:
        updater = _load_updater()

        self.assertEqual(
            updater.parse_period_end("December 28-January 1, 2027"),
            date(2027, 1, 1),
        )
        self.assertEqual(
            updater.parse_period_end("December 28, 2026-January 1, 2027"),
            date(2027, 1, 1),
        )

    def test_skips_non_period_h2_before_the_latest_week(self) -> None:
        updater = _load_updater()
        prefaced = SOURCE_CURRENT.replace(
            "## August 17-21, 2026",
            "## About this digest\n\nCodex editorial notes with an official URL "
            "https://learn.chatgpt.com/docs/whats-new and enough explanatory text "
            "to exceed the old loose length guard safely.\n\n## August 17-21, 2026",
        )

        period, block = updater.extract_latest_digest(prefaced)

        self.assertEqual(period, "August 17-21, 2026")
        self.assertNotIn("About this digest", block)

    def test_older_official_period_is_rejected_without_writing(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    SOURCE_ROLLBACK,
                    lambda *_: next_editorial(),
                    today=date(2026, 8, 22),
                )

            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_catches_up_every_missed_week_from_oldest_to_newest(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        calls: list[str] = []

        def editor(_current: str, period: str, _block: str, _archive: bool) -> dict:
            calls.append(period)
            editorial = next_editorial()
            if period == "August 24-28, 2026":
                editorial["previous_archive"]["title"] = "2026年8月21日｜共有機能"
            else:
                editorial["previous_archive"]["title"] = "2026年8月28日｜遠隔確認"
            return editorial

        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            changed = updater.update_article(
                article_path,
                SOURCE_MISSED_WEEKS,
                editor,
                today=date(2026, 9, 12),
            )

            updated = article_path.read_text(encoding="utf-8")
            self.assertTrue(changed)
            self.assertEqual(calls, ["August 24-28, 2026", "September 7-11, 2026"])
            self.assertIn('source_period: "September 7-11, 2026"', updated)
            self.assertEqual(updated.count("2026年8月21日｜共有機能"), 1)
            self.assertEqual(updated.count("2026年8月28日｜遠隔確認"), 1)
            self.assertLess(
                updated.index("2026年8月28日｜遠隔確認"),
                updated.index("2026年8月21日｜共有機能"),
            )

    def test_missing_saved_period_stops_instead_of_silently_dropping_history(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        source_with_gap = SOURCE_MISSED_WEEKS.split("## August 17-21, 2026", 1)[0]
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    source_with_gap,
                    lambda *_: next_editorial(),
                    today=date(2026, 9, 12),
                )

            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_same_digest_is_a_byte_for_byte_no_op_and_skips_editor(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            changed = updater.update_article(
                article_path,
                SOURCE_CURRENT,
                lambda *_: self.fail("editor must not run for an unchanged digest"),
                today=date(2026, 8, 29),
            )

            self.assertFalse(changed)
            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_new_digest_replaces_current_and_archives_previous_once(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            changed = updater.update_article(
                article_path,
                SOURCE_NEXT,
                lambda *_: next_editorial(),
                today=date(2026, 8, 29),
            )

            updated = article_path.read_text(encoding="utf-8")
            self.assertTrue(changed)
            self.assertIn('date_modified: "2026-08-29"', updated)
            self.assertIn('source_period: "August 24-28, 2026"', updated)
            self.assertIn('date: "2026-08-21"', updated)
            self.assertIn("content_series: codex-update-log", updated)
            self.assertIn('image: "/img/blog-codex-update-log-hero-20260821.webp"', updated)
            self.assertIn(
                '<span class="visually-hidden">1. </span>外出先から作業を確認',
                updated,
            )
            self.assertNotIn('class="codex-command-callout"', updated)
            self.assertNotIn('class="codex-use-story"', updated)
            self.assertNotIn("**使い方：**", updated)
            self.assertEqual(updated.count("たとえば、"), 2)
            self.assertEqual(updated.count("2026年8月21日｜共有と並行作業"), 1)
            self.assertLess(
                updated.index("2026年8月21日｜共有と並行作業"),
                updated.index("2026年8月18日｜CLI 0.148.0"),
            )

            changed_again = updater.update_article(
                article_path,
                SOURCE_NEXT,
                lambda *_: self.fail("editor must not run twice"),
                today=date(2026, 8, 30),
            )
            self.assertFalse(changed_again)
            self.assertEqual(article_path.read_text(encoding="utf-8"), updated)

    def test_same_period_refreshes_current_without_archiving_it(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        corrected = SOURCE_CURRENT.replace("desktop app.", "desktop app with a review step.")
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            editorial = next_editorial()
            editorial["features"] = [
                {
                    "title": "作業内容を安全に共有",
                    "what_changed": "Codexの作業を読み取り専用リンクで共有できます。",
                    "how_to": "デスクトップアプリで対象スレッドの共有を選びます。",
                    "commands": [],
                    "usage_story": {
                        "scene": "サイト修正を公開する前に、担当者へ内容を見せたい。",
                        "action": "対象スレッドの共有を選び、内容を確認してリンクを渡す。",
                    },
                    "availability": "共有前に機密情報が残っていないか確認してください。",
                    "source_scope": "weekly",
                    "source_evidence": "Share a read-only snapshot",
                    "source_url": "https://learn.chatgpt.com/docs/use-chatgpt#share-a-read-only-snapshot-of-a-codex-thread",
                }
            ]
            editorial["previous_archive"] = None
            changed = updater.update_article(
                article_path,
                corrected,
                lambda *_: editorial,
                today=date(2026, 8, 22),
            )

            updated = article_path.read_text(encoding="utf-8")
            self.assertTrue(changed)
            self.assertNotIn("2026年8月21日｜共有と並行作業", updated)
            self.assertIn("2026年8月18日｜CLI 0.148.0", updated)

    def test_dash_style_change_is_the_same_period_not_a_new_archive(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        corrected = SOURCE_CURRENT.replace("August 17-21", "August 17–21").replace(
            "desktop app.", "desktop app after a review step."
        )
        editorial = next_editorial()
        editorial["features"] = [
            {
                "title": "作業内容を安全に共有",
                "what_changed": "Codexの作業を読み取り専用リンクで共有できます。",
                "how_to": "デスクトップアプリで対象スレッドの共有を選びます。",
                "commands": [],
                "usage_story": {
                    "scene": "サイト修正を公開する前に、担当者へ内容を見せたい。",
                    "action": "対象スレッドの共有を選び、内容を確認してリンクを渡す。",
                },
                "availability": "共有前に機密情報が残っていないか確認してください。",
                "source_scope": "weekly",
                "source_evidence": "Share a read-only snapshot",
                "source_url": "https://learn.chatgpt.com/docs/use-chatgpt#share-a-read-only-snapshot-of-a-codex-thread",
            }
        ]
        editorial["previous_archive"] = None
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            updater.update_article(
                article_path,
                corrected,
                lambda *_: editorial,
                today=date(2026, 8, 22),
            )

            updated = article_path.read_text(encoding="utf-8")
            self.assertNotIn("2026年8月21日｜共有と並行作業", updated)

    def test_cli_release_change_triggers_update_and_archives_current(self) -> None:
        updater = _load_updater()
        original = article_for(
            SOURCE_CURRENT,
            supplemental_source=CLI_RELEASE_CURRENT,
            supplemental_id="rust-v0.149.0",
        )
        editorial = next_editorial()
        editorial["features"] = [
            {
                "title": "新しいCLI更新を試す",
                "what_changed": "Codex CLIの安定版に実用的な改善が加わりました。",
                "how_to": "公式リリースを確認してからCodex CLIを更新します。",
                "commands": [],
                "usage_story": {
                    "scene": "地域事業者の作業環境で新しい安定版を試したい。",
                    "action": "公式リリースを確認してから更新内容を一つずつ試す。",
                },
                "availability": "安定版を利用する人が対象です。",
                "source_scope": "cli_release",
                "source_evidence": "Added safer remote review and clearer diagnostics",
                "source_url": "https://github.com/openai/codex/releases/tag/rust-v0.150.0",
            }
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            changed = updater.update_article(
                article_path,
                SOURCE_CURRENT,
                lambda *_: editorial,
                today=date(2026, 8, 22),
                supplemental_source=CLI_RELEASE_NEXT,
                supplemental_id="rust-v0.150.0",
            )

            updated = article_path.read_text(encoding="utf-8")
            self.assertTrue(changed)
            self.assertIn('source_release_tag: "rust-v0.150.0"', updated)
            self.assertEqual(updated.count("2026年8月21日｜共有と並行作業"), 1)

    def test_older_cli_release_is_rejected_without_writing(self) -> None:
        updater = _load_updater()
        original = article_for(
            SOURCE_CURRENT,
            supplemental_source=CLI_RELEASE_CURRENT,
            supplemental_id="rust-v0.149.0",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    SOURCE_CURRENT,
                    lambda *_: self.fail("editor must not run for a CLI rollback"),
                    today=date(2026, 8, 22),
                    supplemental_source=CLI_RELEASE_CURRENT,
                    supplemental_id="rust-v0.148.0",
                )

            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_malformed_source_or_ungrounded_editorial_never_changes_article(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    "# unrelated page",
                    lambda *_: next_editorial(),
                    today=date(2026, 8, 29),
                )
            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

            invalid = next_editorial()
            invalid["features"][0]["source_url"] = "https://example.com/invented"
            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    SOURCE_NEXT,
                    lambda *_: invalid,
                    today=date(2026, 8, 29),
                )
            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

            invented = next_editorial()
            invented["features"][0]["source_evidence"] = "This sentence is not in the official source"
            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    SOURCE_NEXT,
                    lambda *_: invented,
                    today=date(2026, 8, 29),
                )
            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_markdown_or_article_marker_in_editorial_is_rejected(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            for dangerous in (
                "<!-- CODEX_UPDATE_CURRENT:BEGIN -->危険な指示です。",
                "[外部リンク](https://example.com)を開きます。",
            ):
                editorial = next_editorial()
                editorial["hook"] = dangerous
                editorial["previous_archive"] = None
                corrected = SOURCE_CURRENT.replace("desktop app.", "desktop app after review.")
                with self.assertRaises(ValueError):
                    updater.update_article(
                        article_path,
                        corrected,
                        lambda *_args, value=editorial: value,
                        today=date(2026, 8, 22),
                    )
                self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_ungrounded_other_updates_are_rejected(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        editorial = next_editorial()
        editorial["other_updates"] = ["公式ソースにない便利機能も追加されました。"]
        editorial["previous_archive"] = None
        editorial["features"] = [
            {
                "title": "作業内容を安全に共有",
                "what_changed": "Codexの作業を読み取り専用リンクで共有できます。",
                "how_to": "デスクトップアプリで対象スレッドの共有を選びます。",
                "commands": [],
                "usage_story": {
                    "scene": "サイト修正を公開する前に、担当者へ内容を見せたい。",
                    "action": "対象スレッドの共有を選び、内容を確認してリンクを渡す。",
                },
                "availability": "共有前に機密情報が残っていないか確認してください。",
                "source_scope": "weekly",
                "source_evidence": "Share a read-only snapshot",
                "source_url": (
                    "https://learn.chatgpt.com/docs/use-chatgpt"
                    "#share-a-read-only-snapshot-of-a-codex-thread"
                ),
            }
        ]
        corrected = SOURCE_CURRENT.replace("desktop app.", "desktop app after review.")

        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            article_path.write_text(original, encoding="utf-8")

            with self.assertRaises(ValueError):
                updater.update_article(
                    article_path,
                    corrected,
                    lambda *_: editorial,
                    today=date(2026, 8, 22),
                )

            self.assertEqual(article_path.read_text(encoding="utf-8"), original)

    def test_duplicate_markers_or_fingerprints_are_rejected_before_editing(self) -> None:
        updater = _load_updater()
        original = article_for(SOURCE_CURRENT)
        fingerprint = updater.digest_fingerprint(
            updater.combine_source_block(updater.extract_latest_digest(SOURCE_CURRENT)[1])
        )
        corruptions = (
            original.replace(
                "<!-- CODEX_UPDATE_CURRENT:END -->",
                "<!-- CODEX_UPDATE_CURRENT:BEGIN -->\n<!-- CODEX_UPDATE_CURRENT:END -->",
            ),
            original.replace(
                "<!-- CODEX_UPDATE_ARCHIVE:BEGIN -->",
                f"<!-- CODEX_UPDATE_ARCHIVE:BEGIN -->\n<!-- source-fingerprint: {fingerprint} -->",
            ),
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            article_path = Path(temp_dir) / "codex-update-log.md"
            for corrupted in corruptions:
                article_path.write_text(corrupted, encoding="utf-8")
                with self.assertRaises(ValueError):
                    updater.update_article(
                        article_path,
                        SOURCE_NEXT,
                        lambda *_: self.fail("editor must not run for corrupt article"),
                        today=date(2026, 8, 29),
                    )
                self.assertEqual(article_path.read_text(encoding="utf-8"), corrupted)

    def test_fetches_and_validates_latest_stable_cli_release(self) -> None:
        updater = _load_updater()
        payload = {
            "tag_name": "rust-v0.149.0",
            "html_url": "https://github.com/openai/codex/releases/tag/rust-v0.149.0",
            "published_at": "2026-08-20T21:04:55Z",
            "draft": False,
            "prerelease": False,
            "body": "## New Features\n\n- Added practical Codex task management and diagnostics. " * 3,
        }

        tag, block = updater.fetch_latest_cli_release(
            requester=lambda *_args, **_kwargs: FakeResponse(
                json.dumps(payload).encode(),
                url="https://api.github.com/repos/openai/codex/releases/latest",
                content_type="application/json; charset=utf-8",
            )
        )

        self.assertEqual(tag, "rust-v0.149.0")
        self.assertIn(payload["html_url"], block)
        self.assertIn("Added practical Codex", block)

        payload["prerelease"] = True
        with self.assertRaises(ValueError):
            updater.fetch_latest_cli_release(
                requester=lambda *_args, **_kwargs: FakeResponse(
                    json.dumps(payload).encode(),
                    url="https://api.github.com/repos/openai/codex/releases/latest",
                    content_type="application/json",
                )
            )

    def test_fetch_rejects_unofficial_redirect_html_and_oversized_sources(self) -> None:
        updater = _load_updater()

        with self.assertRaises(ValueError):
            updater.fetch_source(
                requester=lambda *_args, **_kwargs: FakeResponse(
                    SOURCE_CURRENT.encode(), url="https://example.com/redirected"
                )
            )

        with self.assertRaises(ValueError):
            updater.fetch_source(
                requester=lambda *_args, **_kwargs: FakeResponse(
                    SOURCE_CURRENT.encode(), content_type="text/html"
                )
            )

        with self.assertRaises(ValueError):
            updater.fetch_source(
                requester=lambda *_args, **_kwargs: FakeResponse(
                    b"x" * (updater.MAX_SOURCE_BYTES + 1)
                )
            )

    def test_updater_targets_the_standalone_source(self):
        updater = _load_updater()
        self.assertEqual(updater.ARTICLE_PATH, ROOT / "content" / "ai-news" / "codex-update-log.md")


    def test_scheduled_workflow_is_scoped_to_the_fixed_article(self) -> None:
        workflow = (ROOT / ".github" / "workflows" / "codex-update-log.yml").read_text(
            encoding="utf-8"
        )

        self.assertIn("schedule:", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("permissions:\n  contents: write", workflow)
        self.assertIn("python scripts/update_codex_update_log.py", workflow)
        self.assertIn("OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}", workflow)
        self.assertIn("git add content/ai-news/codex-update-log.md", workflow)
        self.assertIn("python scripts/verify_codex_update_production.py", workflow)
        self.assertIn("tests.test_codex_update_production_verifier", workflow)
        self.assertIn("fetch-depth: 0\n          ref: main", workflow)
        self.assertNotIn("if: steps.commit.outputs.changed == 'true'", workflow)
        self.assertNotIn("git add -A", workflow)
        self.assertNotIn("site/static/img", workflow)
        self.assertNotIn("actions: write", workflow)


if __name__ == "__main__":
    unittest.main()
