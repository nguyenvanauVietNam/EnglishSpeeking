#!/usr/bin/env python3
"""Validate curriculum index and available day lesson structures. Does NOT judge pedagogy."""
from pathlib import Path
import csv,re,sys,collections
ROOT=Path(__file__).resolve().parents[1]
idx=ROOT/'01_ROADMAP/DAILY_INDEX_1080.csv'
with idx.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
errors=[]
if len(rows)!=1080:errors.append(f'Expected 1080 index rows, found {len(rows)}')
allowed={'PRE_A1':(1,90),'A1':(91,240),'A2':(241,420),'B1':(421,630),'B2':(631,870),'C1':(871,1080)}
for n,r in enumerate(rows,1):
 if r['day']!=f'DAY_{n:04d}':errors.append(f'Index mismatch at row {n}: {r["day"]}')
 if r['level'] not in allowed or not(allowed[r['level']][0]<=n<=allowed[r['level']][1]):errors.append(f'Level mismatch {n}')
ids=[r['topic_id'] for r in rows]
if len(set(ids))!=120:errors.append(f'Expected 120 topic IDs, got {len(set(ids))}')
required=['Mục tiêu','Phát âm','Hội thoại','Shadowing','Role-play','Ghi âm','60 phút','120 phút','Tự đánh giá']
count=0
for r in rows:
 p=ROOT/'LESSONS'/r['level']/(r['day']+'.md')
 if not p.exists():
  errors.append(f'Missing manuscript: {p.relative_to(ROOT)}')
  continue
 count+=1
 t=p.read_text(encoding='utf-8')
 if len(t)<2200:errors.append(f'{p.relative_to(ROOT)} too short to be full lesson')
 for keyword in required:
  if keyword.lower() not in t.lower():errors.append(f'{p.relative_to(ROOT)} missing token {keyword}')
print(f'Index rows: {len(rows)}; unique topics: {len(set(ids))}; lesson files found: {count}; errors: {len(errors)}')
for e in errors[:80]:print('ERROR:',e)
if count==0:print('NOTICE: no completed lessons yet; this is a scaffold.')
if len(errors)>80:print(f'... and {len(errors)-80} more errors')
sys.exit(bool(errors))
