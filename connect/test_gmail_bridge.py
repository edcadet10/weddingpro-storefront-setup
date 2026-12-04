import base64
import json
import unittest
from email.message import EmailMessage
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from googleapiclient.discovery import build
from httplib2 import Response

import gmail_bridge as bridge


class GmailFixture:
    """Exercise the Gmail discovery client with synthetic HTTP responses."""
    def __init__(self, *, labeled=True, remove_on_read=False, size=800):
        self.labeled = labeled
        self.remove_on_read = remove_on_read
        self.size = size
        self.calls = []
        self.api = build("gmail", "v1", http=self, static_discovery=True).users()

    def request(self, uri, method="GET", body=None, headers=None, **kwargs):
        path = urlsplit(uri).path
        query = parse_qs(urlsplit(uri).query)
        if method != "GET":
            raise AssertionError(method)
        self.calls.append((path, query))
        if path.endswith("/labels"):
            data = {"labels": [{"id": "L1", "name": "WeddingPro", "type": "user"}]}
        elif path.endswith("/messages"):
            assert query["labelIds"] == ["L1"]
            data = {"messages": [{"id": "123a"}]}
        elif path.endswith("/messages/123a"):
            data = {"id": "123a", "labelIds": ["L1"] if self.labeled else [],
                    "sizeEstimate": self.size, "payload": {"headers": [
                        {"name": "Subject", "value": "Wedding inquiry in Reno"}]}}
            if query["format"] == ["raw"]:
                if self.remove_on_read:
                    data["labelIds"] = []
                message = EmailMessage()
                message.set_content("<p>Do you deliver to Reno?</p><script>hidden</script>", subtype="html")
                message.add_attachment(b"private attachment", maintype="text", subtype="plain", filename="notes.txt")
                data["raw"] = base64.urlsafe_b64encode(message.as_bytes()).decode()
        else:
            raise AssertionError(path)
        return Response({"status": "200", "content-type": "application/json"}), json.dumps(data).encode()


class InquiryTests(unittest.TestCase):
    def test_label_selection_and_html_only_mail(self):
        fixture = GmailFixture()
        with patch.object(bridge, "mailbox", return_value=fixture.api):
            self.assertEqual(bridge.list_inquiries()[0]["subject"], "Wedding inquiry in Reno")
            self.assertEqual(bridge.read_inquiry("123a")["body"], "Do you deliver to Reno?")

    def test_unlabeled_and_oversized_mail_never_request_body(self):
        for fixture in (GmailFixture(labeled=False), GmailFixture(size=bridge.MAX_BYTES + 1)):
            with self.subTest(fixture=fixture), patch.object(bridge, "mailbox", return_value=fixture.api):
                with self.assertRaises(ValueError):
                    bridge.read_inquiry("123a")
                self.assertFalse(any(q.get("format") == ["raw"] for _, q in fixture.calls))

    def test_removed_label_during_read_never_returns_content(self):
        fixture = GmailFixture(remove_on_read=True)
        with patch.object(bridge, "mailbox", return_value=fixture.api):
            with self.assertRaisesRegex(ValueError, "label changed"):
                bridge.read_inquiry("123a")

    def test_multipart_prefers_plain_and_preserves_supplied_facts(self):
        message = EmailMessage()
        message.set_content("Ceremony on May 8. Is delivery included?")
        message.add_alternative("<p>HTML version</p>", subtype="html")
        self.assertEqual(bridge.message_text(base64.urlsafe_b64encode(message.as_bytes()).decode()),
                         "Ceremony on May 8. Is delivery included?")


if __name__ == "__main__":
    unittest.main()
