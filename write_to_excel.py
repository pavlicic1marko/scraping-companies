import pandas as pd
workers = {'br': 1, 'br2': 2}
df = pd.DataFrame([workers])
df.to_excel("company_data.xlsx", index=False)