from datetime import UTC, datetime, timedelta

from internship_agent.mailbox import GmailMailbox, bounce_search, reply_search

SINCE = datetime(2026, 10, 19, 20, tzinfo=UTC)


def test_a_bounce_notice_from_the_company_is_not_a_reply() -> None:
    # Microsoft 365 bounces come from postmaster@ at the company's own domain (OpsDemo's
    # was once counted as a reply), so replies leave such senders out.
    search = reply_search("@opsdemoai.com", SINCE)
    assert search[:2] == ["FROM", '"@opsdemoai.com"'] and search[-2:] == ["SINCE", "18-Oct-2026"]
    for system in ("postmaster", "mailer-daemon", "no-reply", "noreply"):
        assert f'"{system}"' in search and search[search.index(f'"{system}"') - 2] == "NOT"


def test_bounces_from_gmail_and_from_microsoft_365_both_count() -> None:
    assert bounce_search(" Jamie@OpsDemoAI.com", SINCE) == [
        "OR",
        "FROM",
        '"mailer-daemon"',
        "FROM",
        '"postmaster"',
        "SINCE",
        "18-Oct-2026",
        "BODY",
        '"jamie@opsdemoai.com"',
    ]


def test_a_bounce_that_lands_before_sent_at_is_recorded_still_counts() -> None:
    # Relay Sports: the bounce's INTERNALDATE (whole seconds) fell just before the
    # sent_at recorded once the send returned, so it was missed and a follow-up went out.
    sent_at = datetime(2026, 10, 19, 20, 18, 45, 600000, tzinfo=UTC)
    box = GmailMailbox.__new__(GmailMailbox)
    box._search = lambda *_: [b"1"]  # type: ignore[method-assign]
    box._received = lambda _: [sent_at.replace(microsecond=0)]  # type: ignore[method-assign]
    assert box.bounced("john@relaysports.ai", sent_at)
    box._received = lambda _: [sent_at - timedelta(days=1)]  # type: ignore[method-assign]
    assert not box.bounced("john@relaysports.ai", sent_at)


def test_an_evening_send_searches_from_gmails_day_not_utcs() -> None:
    # 8pm Toronto on Nov 1 is Nov 2 in UTC, but Gmail dates its bounces Nov 1: all 134
    # bounces from that evening's batch were missed when the search began at Nov 2.
    evening = datetime(2026, 11, 2, 0, 19, tzinfo=UTC)
    assert bounce_search("a@b.com", evening)[-3] == "01-Nov-2026"
