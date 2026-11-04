"""Build a role with the exact framework revision; never flashes hardware."""
import argparse,os,subprocess,sys
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('role',choices=['master','node']);parser.add_argument('--dry-run',action='store_true')
args=parser.parse_args();root=Path(__file__).resolve().parent
idf=Path(os.environ.get('IDF_PATH',''))
if not (idf/'tools/idf.py').is_file():parser.error('Activate the ESP-IDF 5.5.3 environment first.')
revision=subprocess.check_output(['git','-C',str(idf),'rev-parse','HEAD'],text=True).strip()
if revision!='2c211b236707889e8400c4dc5644dd5c4ee071e0':parser.error('Use the exact ESP-IDF commit in BUILDING.md.')
source=root/'source/firmware';build=root/'builds'/args.role
defaults=[source/n for n in ('sdkconfig.defaults','sdkconfig.xiao','sdkconfig.beta-common','sdkconfig.beta-'+args.role)]
command=[sys.executable,str(idf/'tools/idf.py'),'-C',str(source),'-B',str(build),'-D','HG_BETA_ROLE='+args.role,'-D','SDKCONFIG='+str(build/'sdkconfig'),'-D','SDKCONFIG_DEFAULTS='+';'.join(str(p) for p in defaults),'build']
if args.dry_run:print(subprocess.list2cmdline(command))
else:subprocess.run(command,check=True)
