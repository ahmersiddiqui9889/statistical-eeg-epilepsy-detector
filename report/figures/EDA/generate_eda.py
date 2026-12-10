#!/usr/bin/env python3
"""Manifest and EDF-header EDA using only the Python standard library."""
import csv, math, re
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / 'iitmandieegs_max' / 'manifest.csv'
OUT = Path(__file__).resolve().parent

with MANIFEST.open(newline='', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

for r in rows:
    r['duration_s'] = float(r['duration_s'])
    r['duration_min'] = r['duration_s'] / 60
    r['n_channels_i'] = int(r['n_channels'])
    r['bytes_i'] = int(r['bytes'])
    r['path'] = ROOT / 'iitmandieegs_max' / r['dest']
    r['exists'] = r['path'].exists()
    tokens = (r.get('sex_name_raw') or '').split()
    r['sex'] = next((t for t in tokens if t in ('M', 'F')), 'Unknown')
    r['header_style'] = 'Fully blanked' if r.get('sex_name_raw') == 'X X X X' else ('Numeric code + name' if tokens and tokens[0].isdigit() else 'Hospital ID + name')
    r['rec_year'] = ('20' + r.get('rec_date','').split('.')[-1]) if r.get('rec_date') and r.get('rec_date','').split('.')[-1].isdigit() else 'Unknown'
    r['bytes_per_ch_s'] = r['bytes_i'] / (r['duration_s'] * r['n_channels_i']) if r['duration_s'] > 0 else None


def edf_header(path):
    try:
        with path.open('rb') as f:
            main = f.read(256)
            if len(main) < 256: return None
            duration = float(main[244:252].decode('ascii', 'ignore').strip())
            ns = int(main[252:256].decode('ascii', 'ignore').strip())
            sig = f.read(ns * 256)
            labels = [sig[i*16:(i+1)*16].decode('ascii','ignore').strip() for i in range(ns)]
            base = ns * 216
            spr = [int(sig[base+i*8:base+(i+1)*8].decode('ascii','ignore').strip()) for i in range(ns)]
            rates = [round(v/duration, 3) for label,v in zip(labels,spr)
                     if 'ANNOTATION' not in label.upper() and duration > 0]
            return {'sfreq': Counter(rates).most_common(1)[0][0] if rates else None,
                    'edf_channels': ns, 'labels': labels}
    except Exception:
        return None

for r in rows:
    r['header'] = edf_header(r['path']) if r['exists'] else None
    r['sfreq'] = r['header']['sfreq'] if r['header'] else None
    r['edf_channels'] = r['header']['edf_channels'] if r['header'] else None


def stats(vals):
    vals = sorted(v for v in vals if v is not None)
    if not vals: return {}
    def q(p):
        i=(len(vals)-1)*p; lo=int(i); hi=min(lo+1,len(vals)-1); return vals[lo]+(vals[hi]-vals[lo])*(i-lo)
    return {'n':len(vals),'min':vals[0],'q1':q(.25),'median':q(.5),'q3':q(.75),'max':vals[-1],'mean':sum(vals)/len(vals)}

# Minimal SVG chart generator.
def bar_chart(filename, title, labels, values, colors=None, ylabel='Count'):
    w,h=900,520; left,bottom=90,100; top,right=75,35
    plot_w,plot_h=w-left-right,h-top-bottom
    vmax=max(values) if values else 1; vmax=max(1, math.ceil(vmax*1.15))
    colors=colors or ['#2a78d6']*len(values)
    bw=plot_w/max(1,len(values)*1.5)
    bars=[]
    for i,(lab,val,col) in enumerate(zip(labels,values,colors)):
        x=left+(i+.25)*plot_w/len(values); bh=plot_h*val/vmax; y=top+plot_h-bh
        bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}"/>')
        bars.append(f'<text x="{x+bw/2:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="16">{val:g}</text>')
        bars.append(f'<text x="{x+bw/2:.1f}" y="{top+plot_h+28}" text-anchor="middle" font-size="14">{lab}</text>')
    ticks=[]
    for j in range(6):
        v=vmax*j/5; y=top+plot_h-plot_h*j/5
        ticks += [f'<line x1="{left}" y1="{y:.1f}" x2="{w-right}" y2="{y:.1f}" stroke="#dddddd"/>',f'<text x="{left-12}" y="{y+5:.1f}" text-anchor="end" font-size="13">{v:.0f}</text>']
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="100%" height="100%" fill="white"/><text x="{w/2}" y="35" text-anchor="middle" font-size="22" font-family="sans-serif" font-weight="bold">{title}</text>
{''.join(ticks)}<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#333"/><line x1="{left}" y1="{top+plot_h}" x2="{w-right}" y2="{top+plot_h}" stroke="#333"/>
{''.join(bars)}<text x="22" y="{top+plot_h/2}" transform="rotate(-90 22 {top+plot_h/2})" text-anchor="middle" font-size="15">{ylabel}</text>
</svg>'''
    (OUT/filename).write_text(svg, encoding='utf-8')

class_counts=Counter(r['group'] for r in rows)
channel_counts=Counter(r['n_channels_i'] for r in rows)
sfreq_counts=Counter(str(r['sfreq']).rstrip('0').rstrip('.') if r['sfreq'] is not None else 'unavailable' for r in rows)
bands=Counter('under 1 min' if r['duration_min']<1 else '1-10 min' if r['duration_min']<10 else '10-20 min' if r['duration_min']<20 else '20-40 min' if r['duration_min']<40 else '40-120 min' if r['duration_min']<120 else '120+ min' for r in rows)

bar_chart('01_class_balance.svg','Class balance',['Healthy','Epileptic'],[class_counts['healthy'],class_counts['epileptic']],['#2a78d6','#eb6834'])
bar_chart('02_channel_count.svg','EDF channel count',[str(k) for k in sorted(channel_counts)],[channel_counts[k] for k in sorted(channel_counts)],ylabel='Recordings')
keys=sorted(sfreq_counts, key=lambda x: (x=='unavailable', float(x) if x!='unavailable' else 0))
bar_chart('03_sampling_rates.svg','Sampling rates from EDF headers',keys,[sfreq_counts[k] for k in keys],ylabel='Files')
order=['under 1 min','1-10 min','10-20 min','20-40 min','40-120 min','120+ min']
bar_chart('04_duration_bands.svg','Recording duration bands',order,[bands[k] for k in order],ylabel='Recordings')

sex_counts=Counter(r['sex'] for r in rows)
header_counts=Counter(r['header_style'] for r in rows)
year_counts=Counter(r['rec_year'] for r in rows)
size_bands=Counter('under 10 MB' if r['bytes_i']<10e6 else '10-50 MB' if r['bytes_i']<50e6 else '50-200 MB' if r['bytes_i']<200e6 else '200+ MB' for r in rows)
bar_chart('05_sex_metadata.svg','Sex metadata extracted from manifest',sorted(sex_counts),[sex_counts[k] for k in sorted(sex_counts)],ylabel='Recordings')
bar_chart('06_recording_year.svg','Recording year',sorted(year_counts),[year_counts[k] for k in sorted(year_counts)],ylabel='Recordings')
bar_chart('07_file_size_bands.svg','EDF file-size bands', ['under 10 MB','10-50 MB','50-200 MB','200+ MB'], [size_bands[k] for k in ['under 10 MB','10-50 MB','50-200 MB','200+ MB']],ylabel='Files')
bar_chart('08_header_style.svg','EDF header-style categories',sorted(header_counts),[header_counts[k] for k in sorted(header_counts)],ylabel='Recordings')

lines=['# Exploratory data analysis','',f'- Manifest: `{MANIFEST}`',f'- Total manifest rows: **{len(rows)}**',f'- Unique patient IDs: **{len(set(r["patient_id"] for r in rows))}**',f'- Class balance: healthy **{class_counts["healthy"]}**, epileptic **{class_counts["epileptic"]}**',f'- Duplicate patient IDs: **{len(rows)-len(set(r["patient_id"] for r in rows))}**',f'- Duplicate SHA-256 hashes: **{len(rows)-len(set(r["sha256"] for r in rows))}**',f'- Missing files on disk: **{sum(not r["exists"] for r in rows)}**',f'- Recordings shorter than 60 s: **{sum(r["duration_s"]<60 for r in rows)}**',f'- Recordings shorter than 5 min: **{sum(r["duration_min"]<5 for r in rows)}**','', '## Continuous summaries']
for name, vals in [('Duration (min)',[r['duration_min'] for r in rows]),('EDF channels',[r['edf_channels'] for r in rows]),('Sampling rate (Hz)',[r['sfreq'] for r in rows])]:
    s=stats(vals)
    lines.append(f'- **{name}**: n={s.get("n",0)}, min={s.get("min"):.2f}, Q1={s.get("q1"):.2f}, median={s.get("median"):.2f}, Q3={s.get("q3"):.2f}, max={s.get("max"):.2f}')
lines += ['', '## Additional manifest findings', f'- Sex metadata: {dict(sex_counts)}', f'- Header-style categories: {dict(header_counts)}', f'- Recording years: {dict(sorted(year_counts.items()))}', f'- Missing DOB values: {sum(not r.get("dob") for r in rows)}', f'- Missing/blank sex metadata: {sex_counts["Unknown"]}', f'- File-size bands: {dict(size_bands)}', '', '## Decisions supported by the EDA', '- Preserve the class labels but use patient-level splits.', '- Standardize to the fixed 19-channel montage because EDF channel counts vary.', '- Use 125 Hz as the common analysis sampling rate after preprocessing.', '- Exclude recordings below the minimum usable duration and reject contaminated windows.', '- Inspect recording properties and metadata as possible confounds rather than treating them as predictive EEG features.', '- Use robust window summaries because recording duration and amplitude distributions are heterogeneous.']
(OUT/'eda_summary.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
print(f'Wrote EDA outputs to {OUT}')
print('Sampling rates:', dict(sfreq_counts))
