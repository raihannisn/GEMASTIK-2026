import pandas as pd

# Load CSV
df = pd.read_csv(r'C:\Users\raiha\Downloads\19k.csv')

print('CSV File Analysis:')
print('='*80)
print(f'Total rows: {len(df)}')
print(f'Columns: {list(df.columns)}')
print()
print('Column Info:')
for col in df.columns:
    print(f'  {col}: {df[col].dtype}')
print()
print('Class Distribution:')
print(df['is_judol'].value_counts())
print()

judol_count = (df['is_judol']==1).sum()
safe_count = (df['is_judol']==0).sum()
total = len(df)

print(f'JUDOL: {judol_count} ({judol_count/total*100:.1f}%)')
print(f'SAFE: {safe_count} ({safe_count/total*100:.1f}%)')
print()

print('Sample JUDOL comments:')
judol_samples = df[df['is_judol']==1][['text_clean', 'suspicion_score']].head(3)
for idx, row in judol_samples.iterrows():
    print(f"  [{row['suspicion_score']}] {row['text_clean'][:60]}...")
print()

print('Sample SAFE comments:')
safe_samples = df[df['is_judol']==0][['text_clean']].head(3)
for idx, row in safe_samples.iterrows():
    print(f"  {row['text_clean'][:60]}...")
