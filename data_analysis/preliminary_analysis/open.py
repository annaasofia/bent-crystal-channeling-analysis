import ROOT
# make data_analysis/ importable (paths.py, plotting_utils.py) from this subfolder
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import data_file

f = ROOT.TFile.Open(data_file(sys.argv[1]))

if not f or f.IsZombie():
    print("Error: file has not opened correctly.")
    sys.exit(1)

tree = f.Get("simpleEvent")

if not tree:
    print("Error: tree not found.")
    sys.exit(2)

events = tree.GetEntries()
print(f"File has opened correctly!\nTree contains {events} events.")
print("="*50)

list_branches = tree.GetListOfBranches()

for branch in list_branches:
    name_branch = branch.GetName()
    print(f"Branch: {name_branch}")

    list_leaves = branch.GetListOfLeaves()
    for leaf in list_leaves:
        name_leaf = leaf.GetName()
        type_leaf = leaf.GetTypeName()
        print(f"     Leaf: {name_leaf} - type {type_leaf}")
    
    print('-'*40)

print(f"Tree contains {events} events.")
