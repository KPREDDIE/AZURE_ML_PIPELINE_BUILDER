import argparse
import os
import pandas as pd
from sklearn.model_selection import train_test_split

parser = argparse.ArgumentParser()
parser.add_argument("--input_data", type=str, required=True)
parser.add_argument("--train_data", type=str, required=True)
parser.add_argument("--test_data", type=str, required=True)
args = parser.parse_args()

os.makedirs(args.train_data, exist_ok=True)
os.makedirs(args.test_data, exist_ok=True)

df = pd.read_csv(args.input_data)
train_df, test_df = train_test_split(df, test_size=0.3, random_state=42, stratify=df["target"])

train_df.to_csv(os.path.join(args.train_data, "train.csv"), index=False)
test_df.to_csv(os.path.join(args.test_data, "test.csv"), index=False)
print("Prepared train and test datasets.")
