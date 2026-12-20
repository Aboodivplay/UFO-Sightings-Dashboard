"""Load the Stage 1 export with report IDs replacing free text."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
BASE = ['city','state','country','shape','duration_seconds','report_id','latitude','longitude','sighted_year','sighted_month','sighted_day','sighted_hour','sighted_minute','documented_year','documented_month','documented_day']
FEATURES = ['documented_date','sighted_at','year','month','hour','weekday','duration_minutes','log10_duration','reporting_lag_days_raw','negative_lag','reporting_lag_days','time_period','duration_iqr_outlier']

def read_clean(path):
    df=pd.read_csv(path,keep_default_na=False,na_values=[''])
    missing=set(BASE+FEATURES)-set(df.columns)
    if missing: raise ValueError('Missing Stage 1 columns: '+', '.join(sorted(missing)))
    df=df[BASE+FEATURES].copy()
    for c in ['sighted_at','documented_date']: df[c]=pd.to_datetime(df[c],errors='coerce')
    for c in ['year','month','hour','duration_seconds','duration_minutes','log10_duration','latitude','longitude','reporting_lag_days']:
        df[c]=pd.to_numeric(df[c],errors='coerce')
    for c in ['negative_lag','duration_iqr_outlier']:
        vals=df[c].astype(str).str.lower()
        if not vals.isin(['true','false','1','0']).all(): raise ValueError(f'Unexpected boolean: {c}')
        df[c]=vals.isin(['true','1'])
    return df

def validate_stage1(df):
    """Guard against silently switching to another extract. These are documented checks, not a file hash."""
    checks={'rows':(len(df),60630),'columns':(len(df.columns),29),'duplicates':(int(df.duplicated().sum()),0),
            'US reports':(int(df.country.eq('US').sum()),60630),'2012 reports':(int(df.year.eq(2012).sum()),6096),
            'light reports':(int(df['shape'].eq('light').sum()),12893),'duration median':(float(df.duration_seconds.median()),180),
            'outlier flags':(int(df.duration_iqr_outlier.sum()),7753),'negative lag':(int(df.negative_lag.sum()),1),
            'last date':(str(df.sighted_at.max()),'2014-05-08 00:00:00'),'first date':(str(df.sighted_at.min()),'1910-06-01 15:00:00')}
    failed=[f'{k}: got {a}, expected {b}' for k,(a,b) in checks.items() if a!=b]
    if failed: raise ValueError('Stage 1 checks failed:\n'+'\n'.join(failed))
    return checks

def load_data():
    df=read_clean(ROOT/'data/ufo_sightings_cleaned.csv.gz')
    validate_stage1(df)
    return df

def filter_data(df,years,states,shapes,hours,log_range,exclude_flags=False):
    mask=df.year.between(*years)&df.hour.between(*hours)&df.log10_duration.between(*log_range)
    if states: mask &= df.state.isin(states)
    if shapes: mask &= df['shape'].isin(shapes)
    if exclude_flags: mask &= ~df.duration_iqr_outlier
    return df.loc[mask].copy()

