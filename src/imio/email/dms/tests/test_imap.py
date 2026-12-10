from imio.email.dms.imap import IMAPEmailHandler
from unittest.mock import MagicMock

import imaplib
import unittest


class TestIMAPEmailHandler(unittest.TestCase):
    def test_disconnect_lost_connection(self):
        """Disconnecting a connection dropped by the server does not raise"""
        handler = IMAPEmailHandler()
        handler.connection = MagicMock()
        handler.connection.close.side_effect = imaplib.IMAP4.abort("socket error: [Errno 32] Broken pipe")
        handler.disconnect()
        handler.connection.logout.assert_called_once()
