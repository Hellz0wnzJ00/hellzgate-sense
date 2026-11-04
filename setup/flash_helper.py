# SPDX-License-Identifier: GPL-3.0-only
"""HellzGate Sense setup. No hardware access at import; writes require GUI confirmation."""
from pathlib import Path
import csv, hashlib, json, re, struct, subprocess, sys, tempfile

ROOT=Path(__file__).resolve().parent
NVS_OFFSET=0x9000
NVS_SIZE=0x5000

def validate_network(ssid,password):
    if not 1<=len(ssid.encode('utf-8'))<=32 or any(ord(c)<32 or ord(c)==127 for c in ssid):
        raise ValueError('Hotspot name must be 1–32 UTF-8 bytes, without control characters.')
    if not 8<=len(password)<=63 or any(ord(c)<32 or ord(c)>126 for c in password):
        raise ValueError('Use an 8–63 character password with standard printable characters.')

def nvs_csv(path,ssid,password,role,slot):
    validate_network(ssid,password)
    if role not in ('master','node') or not 1<=slot<=20:raise ValueError('Choose a role and node number 1–20.')
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerows([['key','type','encoding','value'],['hgsense','namespace','',''],['ssid','data','string',ssid],['password','data','string',password]])
        if role=='node':writer.writerows([['hellzgate','namespace','',''],['node_id','data','u8',slot-1]])

def checked_images(bundle,role):
    bundle=Path(bundle).resolve();manifest=json.loads((bundle/'manifest.json').read_text())
    if manifest.get('target')!='esp32c5' or manifest.get('flash_size')!='8MB' or manifest.get('transport_protocol')!='0x8202' or manifest.get('credentials_embedded') is not False:
        raise ValueError('This is not a compatible credential-free Sense bundle.')
    images=manifest['roles'][role]['images'];by_offset={int(i['offset'],0):i for i in images}
    if len(images)!=3 or set(by_offset)!={0x2000,0x8000,0x10000}:raise ValueError('Unexpected firmware layout.')
    limits={0x2000:0x8000,0x8000:0x9000,0x10000:0x410000};result=[]
    for offset,image in sorted(by_offset.items()):
        path=(bundle/image['file']).resolve()
        if not path.is_relative_to(bundle) or not path.is_file():raise ValueError('Invalid image path.')
        data=path.read_bytes()
        if len(data)!=image['bytes'] or offset+len(data)>limits[offset] or hashlib.sha256(data).hexdigest()!=image['sha256']:
            raise ValueError('Firmware checksum or size mismatch: '+path.name)
        if offset==0x8000:
            partitions={}
            for at in range(0,len(data)-31,32):
                magic,kind,sub,begin,size,label,flags=struct.unpack_from('<HBBII16sI',data,at)
                if magic!=0x50aa:break
                partitions[label.split(b'\0',1)[0].decode('ascii')]=(kind,sub,begin,size)
            if partitions.get('nvs')!=(1,2,NVS_OFFSET,NVS_SIZE) or partitions.get('factory')!=(0,0,0x10000,0x400000):
                raise ValueError('Firmware partition table does not match this setup helper.')
        result.extend([hex(offset),str(path)])
    return result,manifest

def run_tool(args):
    p=subprocess.run([sys.executable,*args],capture_output=True,text=True,timeout=240,
        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:raise RuntimeError((p.stdout+'\n'+p.stderr)[-3500:])
    return p.stdout+'\n'+p.stderr

def identify(port):
    output=run_tool(['-m','esptool','--chip','esp32c5','--no-stub','--before','no_reset','--after','no_reset','-p',port,'flash_id'])
    if not re.search(r'Detected flash size:\s*8MB\b',output):raise ValueError('This beta requires a verified ESP32-C5 with 8 MB flash.')
    # C5 reports an eight-byte MAC before its six-byte BASE MAC. Never truncate it.
    address=r'((?:[0-9a-f]{2}:){5}[0-9a-f]{2})'
    match=re.search(r'^BASE MAC:[ \t]*'+address+r'[ \t]*\r?$',output,re.I|re.M)
    if not match:match=re.search(r'^MAC:[ \t]*'+address+r'[ \t]*\r?$',output,re.I|re.M)
    if not match:raise ValueError('Could not confirm the device identity.')
    return match.group(1).lower(),output

def provision(bundle,role,slot,ssid,password,port,expected_mac):
    # Revalidate everything immediately before writing, after the user confirms.
    images,manifest=checked_images(bundle,role);validate_network(ssid,password)
    mac,_=identify(port)
    if mac!=expected_mac:raise ValueError('The connected device changed. Read its identity again.')
    with tempfile.TemporaryDirectory(prefix='hellzgate-setup-') as temp:
        source=Path(temp)/'settings.csv';binary=Path(temp)/'settings.bin'
        nvs_csv(source,ssid,password,role,slot)
        run_tool(['-m','esp_idf_nvs_partition_gen','generate',str(source),str(binary),hex(NVS_SIZE)])
        if binary.stat().st_size!=NVS_SIZE:raise ValueError('Unexpected settings image size.')
        # NVS replacement stays below 0xe000. No erase_flash or storage write.
        output=run_tool(['-m','esptool','--chip','esp32c5','--no-stub','--before','no_reset','-p',port,'--baud','460800','--after','hard_reset','write_flash','--flash_mode','dio','--flash_freq','80m','--flash_size','8MB',*images,hex(NVS_OFFSET),str(binary)])
    return output,manifest

def main():
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    from serial.tools import list_ports
    import threading,queue
    window=tk.Tk();window.title('HellzGate Sense · Guided setup');window.geometry('740x700');window.minsize(640,600)
    window.configure(bg='#101014');style=ttk.Style();style.theme_use('clam')
    style.configure('.',background='#19191f',foreground='#eee',fieldbackground='#25252c');style.configure('TButton',padding=8)
    frame=ttk.Frame(window,padding=22);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='HELLZGATE SENSE',font=('Segoe UI',20,'bold'),foreground='#ff465a').pack(anchor='w')
    ttk.Label(frame,text='2.4 GHz Wi-Fi motion sensing · built on ESPectre\nOne master + Sense nodes. Use the same hotspot details for every device.',wraplength=650).pack(anchor='w',pady=12)
    default_bundle=ROOT/'firmware' if (ROOT/'firmware').exists() else ROOT.parent/'artifacts/0.1.4-sense-beta1'
    bundle=tk.StringVar(value=str(default_bundle));role=tk.StringVar(value='node');slot=tk.StringVar(value='1');port=tk.StringVar();ssid=tk.StringVar(value='HellzGate-Sense');password=tk.StringVar()
    inputs=[]
    def field(label,var,values=None,secret=False):
        row=ttk.Frame(frame);row.pack(fill='x',pady=5);ttk.Label(row,text=label,width=21).pack(side='left')
        entry=ttk.Combobox(row,textvariable=var,values=values,state='readonly') if values is not None else ttk.Entry(row,textvariable=var,show='•' if secret else '')
        entry.pack(side='left',fill='x',expand=True);inputs.append((entry,values is not None));return entry
    field('Firmware folder',bundle)
    browse=ttk.Button(frame,text='Choose firmware folder',command=lambda:bundle.set(filedialog.askdirectory() or bundle.get()));browse.pack(anchor='e')
    field('Device role',role,['master','node']);field('Sense node number',slot,[str(n) for n in range(1,21)])
    port_box=field('USB port',port,[])
    def refresh():
        ports=[p.device for p in list_ports.comports()];port_box.configure(values=ports)
        if port.get() not in ports:port.set(ports[0] if len(ports)==1 else '')
    refresh_button=ttk.Button(frame,text='Refresh ports',command=refresh);refresh_button.pack(anchor='e');refresh()
    field('Custom hotspot name',ssid);field('Hotspot password',password,secret=True)
    ttk.Label(frame,text='Keep the antenna attached. Connect one C5 by USB. Before Read device, hold BOOT, tap RESET, then release BOOT. Keep it in download mode until flashing finishes. Node numbers must be unique within your array.',wraplength=650).pack(anchor='w',pady=10)
    status=tk.StringVar(value='Choose a matching firmware bundle, then read the device identity.')
    ttk.Label(frame,textvariable=status,wraplength=650).pack(anchor='w',pady=8)
    output=tk.Text(frame,height=8,bg='#101014',fg='#ddd',font=('Consolas',9),state='disabled');output.pack(fill='both',expand=True)
    events=queue.Queue();state={'busy':False,'identity':None};registry_path=ROOT/'device-assignments.json'
    try: registry=json.loads(registry_path.read_text());assert isinstance(registry,dict)
    except (OSError,ValueError,AssertionError):registry={}
    def log(text):output.configure(state='normal');output.insert('end',text+'\n');output.see('end');output.configure(state='disabled')
    def controls(on):
        state['busy']=not on
        for widget,combo in inputs:widget.configure(state=('readonly' if combo else 'normal') if on else 'disabled')
        for widget in (inspect_button,flash_button,browse,refresh_button):widget.configure(state='normal' if on else 'disabled')
    def background(work,done):
        controls(False)
        def job():
            try:events.put((done,work(),None))
            except Exception as e:events.put((done,None,str(e)))
        threading.Thread(target=job,daemon=True).start()
    def inspect():
        p=port.get()
        if not p:return messagebox.showerror('Select a port','Choose the C5 USB port.')
        state['identity']=None;status.set('Reading the C5 identity. No flash contents are being written.')
        def done(result,error):
            if error:log(error);status.set('Device not confirmed. Check the USB cable and BOOT/RESET.');return
            mac,text=result;state['identity']=(p,mac);log(text);status.set('Confirmed '+p+' · '+mac+'. Leave it in download mode and review settings before flashing.')
        background(lambda:identify(p),done)
    def flash():
        values=(bundle.get(),role.get(),int(slot.get()),ssid.get(),password.get(),port.get())
        b,r,s,network,secret,p=values
        try:
            validate_network(network,secret);_,manifest=checked_images(b,r)
            if not state['identity'] or state['identity'][0]!=p:raise ValueError('Read and confirm this device first.')
            mac=state['identity'][1];group=hashlib.sha256(network.encode()).hexdigest();key=group+':'+str(s)
            if r=='node' and key in registry and registry[key]!=mac:raise ValueError('This node number is already assigned by this helper. Choose another number.')
        except Exception as e:return messagebox.showerror('Check setup',str(e))
        description='Master' if r=='master' else 'Sense Node '+str(s)
        if not messagebox.askyesno('Confirm firmware replacement',f'{description}\n{p} · {mac}\nVersion {manifest["version"]}\nHotspot: {network}\n\nThis replaces this C5’s firmware AND all existing NVS settings, including its old identity and Wi-Fi settings. No backup is made. Other devices are not flashed.\n\nContinue?'):return
        status.set('Flashing '+description+'. Leave USB connected until completion.')
        def done(result,error):
            if error:log(error);status.set('Flash not confirmed. Leave this device out of service and retry setup.');return
            log(result[0]);state['identity']=None
            if r=='node':
                registry[key]=mac
                try:registry_path.write_text(json.dumps(registry,indent=2))
                except OSError:log('Could not save node assignments. Record this node number manually.')
                used={int(k.split(':')[1]) for k in registry if k.startswith(group+':')}
                free=next((n for n in range(1,21) if n not in used),s);slot.set(str(free))
            status.set(description+' flashed and verified by the flashing tool. If needed, tap RESET. Re-read the next device before flashing it.')
        background(lambda:provision(*values,mac),done)
    buttons=ttk.Frame(frame);buttons.pack(fill='x',pady=12)
    inspect_button=ttk.Button(buttons,text='1 · Read device',command=inspect);inspect_button.pack(side='left')
    flash_button=ttk.Button(buttons,text='2 · Flash selected device',command=flash);flash_button.pack(side='right')
    def pump():
        try:
            while True:
                done,result,error=events.get_nowait();controls(True);done(result,error)
        except queue.Empty:pass
        window.after(100,pump)
    def close():
        if state['busy']:messagebox.showinfo('Setup running','Wait for the current device operation to finish.');return
        window.destroy()
    window.protocol('WM_DELETE_WINDOW',close);pump();window.mainloop()

if __name__=='__main__':main()
