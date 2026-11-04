import csv,hashlib,json,struct,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import flash_helper as h

class SetupTests(unittest.TestCase):
    def bundle(self,root):
        manifest={'target':'esp32c5','flash_size':'8MB','transport_protocol':'0x8202','credentials_embedded':False,'version':'fixture','roles':{}}
        table=struct.pack('<HBBII16sI',0x50aa,1,2,0x9000,0x5000,b'nvs',0)+struct.pack('<HBBII16sI',0x50aa,0,0,0x10000,0x400000,b'factory',0)
        for role in ('master','node'):
            (root/role).mkdir();images=[]
            for offset,data in ((0x2000,b'boot'),(0x8000,table),(0x10000,b'application')):
                name=f'{role}/{offset:x}.bin';(root/name).write_bytes(data);images.append({'file':name,'offset':hex(offset),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
            manifest['roles'][role]={'images':images}
        (root/'manifest.json').write_text(json.dumps(manifest));return manifest
    def test_network(self):
        h.validate_network('A'*32,'valid-password');h.validate_network('é'*16,'valid-password')
        for ssid,pw in [('', 'valid-password'),('é'*17,'valid-password'),('bad\nname','valid-password'),('ok','short'),('ok','bad\npassword')]:
            with self.assertRaises(ValueError):h.validate_network(ssid,pw)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'nvs.csv';h.nvs_csv(p,'My, "Gate"','password,quote"','node',20)
            rows=list(csv.reader(p.read_text(encoding='utf-8').splitlines()));self.assertIn(['ssid','data','string','My, "Gate"'],rows);self.assertIn(['node_id','data','u8','19'],rows)
            h.nvs_csv(p,'Gate','valid-password','master',1);self.assertNotIn('node_id',p.read_text())
    def test_bundle_guards(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);m=self.bundle(root);h.checked_images(root,'node')
            (root/'node/10000.bin').write_bytes(b'changed')
            with self.assertRaises(ValueError):h.checked_images(root,'node')
            m['credentials_embedded']=True;(root/'manifest.json').write_text(json.dumps(m))
            with self.assertRaises(ValueError):h.checked_images(root,'master')
    def test_partition_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);m=self.bundle(root);image=m['roles']['node']['images'][1];p=root/image['file'];data=bytearray(p.read_bytes());struct.pack_into('<I',data,8,0x6000);p.write_bytes(data);image['sha256']=hashlib.sha256(data).hexdigest();(root/'manifest.json').write_text(json.dumps(m))
            with self.assertRaises(ValueError):h.checked_images(root,'node')
    def test_write_plan_and_identity(self):
        calls=[]
        def run(args):
            calls.append(args)
            if 'esp_idf_nvs_partition_gen' in args:Path(args[-2]).write_bytes(b'\xff'*h.NVS_SIZE)
            return 'fixture verified'
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);self.bundle(root)
            with patch.object(h,'identify',return_value=('aa:bb:cc:dd:ee:ff','fixture')),patch.object(h,'run_tool',side_effect=run):
                h.provision(root,'node',20,'Gate','valid-password','COM999','aa:bb:cc:dd:ee:ff')
                self.assertIn('--no-stub',calls[-1]);self.assertIn('write_flash',calls[-1]);self.assertEqual(calls[-1][-2],'0x9000');self.assertNotIn('erase_flash',calls[-1]);self.assertNotIn('valid-password',str(calls))
                self.assertEqual(calls[-1][calls[-1].index('--before')+1],'no_reset')
                self.assertFalse(Path(calls[-1][-1]).exists(),'temporary credentials should be removed')
                before=len(calls)
                with self.assertRaises(ValueError):h.provision(root,'node',20,'Gate','valid-password','COM999','different')
                self.assertEqual(len(calls),before,'identity mismatch must not write anything')
    def test_c5_identity_and_download_mode(self):
        output='Chip is ESP32-C5 (revision v1.0)\r\nMAC: 02:11:22:ff:fe:33:44:55\r\nBASE MAC: 02:11:22:33:44:55\r\nMAC_EXT: ff:fe\r\nDetected flash size: 8MB\r\n'
        with patch.object(h,'run_tool',return_value=output) as run:
            self.assertEqual(h.identify('COM999')[0],'02:11:22:33:44:55')
            args=run.call_args.args[0]
            self.assertEqual(args[args.index('--before')+1],'no_reset')
            self.assertEqual(args[args.index('--after')+1],'no_reset')
            self.assertNotIn('write_flash',args)
    def test_identity_rejects_extended_mac_without_base(self):
        with patch.object(h,'run_tool',return_value='Detected flash size: 8MB\nMAC: 02:11:22:ff:fe:33:44:55\n'):
            with self.assertRaises(ValueError):h.identify('COM999')
        with patch.object(h,'run_tool',return_value='Detected flash size: 8MB\nMAC: aa:bb:cc:dd:ee:ff\n'):
            self.assertEqual(h.identify('COM999')[0],'aa:bb:cc:dd:ee:ff')
    def test_chip_size_guard(self):
        with patch.object(h,'run_tool',return_value='Detected flash size: 4MB\nMAC: aa:bb:cc:dd:ee:ff'):
            with self.assertRaises(ValueError):h.identify('COM999')

if __name__=='__main__':unittest.main()
