import ftplib
import io
import posixpath
import unittest
import zipfile
import json
from scripts.deploy_ovh import backup_current_site

class FakeFTP:
    def __init__(self):
        self.current = '/www'
        self.dirs = {'/', '/www', '/www/img'}
        self.files = {'/www/index.html': b'home', '/www/tarifs.html': b'tarifs', '/www/.htaccess': b'policy', '/www/img/a.webp': b'img'}
        self.writes = []
        self.corrupt_backup = False
        self.fail_read = None
    def absolute(self, name):
        return posixpath.normpath(posixpath.join(self.current, name))
    def pwd(self):
        return self.current
    def cwd(self, name):
        p = self.absolute(name)
        if p not in self.dirs:
            raise ftplib.error_perm('missing')
        self.current = p
    def mkd(self, name):
        self.dirs.add(self.absolute(name))
    def mlsd(self, facts=None):
        for d in self.dirs:
            if d != self.current and posixpath.dirname(d) == self.current:
                yield posixpath.basename(d), {'type':'dir'}
        for p, data in self.files.items():
            if posixpath.dirname(p) == self.current:
                yield posixpath.basename(p), {'type':'file', 'size':str(len(data))}
    def retrbinary(self, command, writer):
        path = self.absolute(command.removeprefix('RETR '))
        if path == self.fail_read:
            raise ftplib.error_perm('read failed')
        data = self.files[path]
        writer(data + b'corrupt' if self.corrupt_backup and path.startswith('/ungelec-backups/') else data)
    def storbinary(self, command, source, blocksize=65536):
        path = self.absolute(command.removeprefix('STOR '))
        self.writes.append(path)
        self.files[path] = source.read()

class BackupTests(unittest.TestCase):
    def test_backup_copies_all_files_including_hidden_outside_public_root(self):
        f = FakeFTP()
        p = backup_current_site(f)
        self.assertEqual(f.pwd(), '/www')
        self.assertTrue(p.startswith('/ungelec-backups/'))
        self.assertEqual(f.writes, [p])
        with zipfile.ZipFile(io.BytesIO(f.files[p])) as z:
            self.assertEqual(z.read('www/.htaccess'), b'policy')
            self.assertEqual(z.read('www/img/a.webp'), b'img')
            records = json.loads(z.read('manifest.json'))['files']
            self.assertEqual(len(records), 4)
    def test_failed_read_prevents_backup_and_public_write(self):
        f = FakeFTP()
        f.fail_read = '/www/tarifs.html'
        with self.assertRaises(ftplib.error_perm):
            backup_current_site(f)
        self.assertFalse(f.writes)
    def test_corrupted_archive_fails_closed(self):
        f = FakeFTP()
        f.corrupt_backup = True
        with self.assertRaisesRegex(RuntimeError, 'SHA-256'):
            backup_current_site(f)
        self.assertEqual(f.pwd(), '/www')
        self.assertTrue(all(p.startswith('/ungelec-backups/') for p in f.writes))
    def test_missing_tarifs_blocks_deployment(self):
        f = FakeFTP()
        del f.files['/www/tarifs.html']
        with self.assertRaisesRegex(RuntimeError, 'incomplet'):
            backup_current_site(f)
        self.assertFalse(f.writes)
    def test_wrong_root_fails_closed(self):
        f = FakeFTP()
        f.cwd('..')
        with self.assertRaisesRegex(RuntimeError, 'www'):
            backup_current_site(f)
        self.assertFalse(f.writes)
