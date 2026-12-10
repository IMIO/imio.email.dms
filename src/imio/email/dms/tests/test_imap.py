from imio.email.dms.imap import IMAPEmailHandler

import imaplib
import socket
import threading
import unittest


def fake_imap_server():
    """Accepts one client, answers its CAPABILITY, then drops it as dovecot does after 30 minutes of inactivity"""
    server = socket.create_server(("127.0.0.1", 0))

    def serve():
        conn, _ = server.accept()
        with conn, conn.makefile("rb") as rfile:
            conn.sendall(b"* OK ready\r\n")
            tag = rfile.readline().split()[0]
            conn.sendall(b"* CAPABILITY IMAP4rev1\r\n" + tag + b" OK done\r\n")
            conn.sendall(b"* BYE Disconnected for inactivity.\r\n")
        server.close()

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    return server.getsockname()[1], thread


class TestIMAPEmailHandler(unittest.TestCase):
    def test_disconnect_lost_connection(self):
        """Disconnecting a connection dropped by the server does not raise and closes the socket"""
        port, server_thread = fake_imap_server()
        handler = IMAPEmailHandler()
        handler.connection = imaplib.IMAP4("127.0.0.1", port)
        handler.connection.state = "SELECTED"
        server_thread.join()
        # as process_mails: the check before sending to the webservice gets the BYE, then the socket is broken
        with self.assertRaisesRegex(imaplib.IMAP4.abort, "Disconnected for inactivity"):
            handler.connection.fetch("1", "(FLAGS)")
        handler.disconnect()
        self.assertEqual(handler.connection.sock.fileno(), -1)
