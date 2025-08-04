import csv
from collections import defaultdict
from itertools import combinations


class AprioriAlgorithm:
    def __init__(self, min_support):
        self.min_support = min_support
        self.transactions = []
        self.frequent_itemsets = {}
        
    def load_data(self, filename, max_rows=None):
        print(f"Loading data from {filename}...")
        self.transactions = []
        
        with open(filename, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            row_count = 0
            
            for row in csv_reader:
                if max_rows and row_count >= max_rows:
                    break
                    
                # Clean up items
                transaction = []
                for item in row:
                    item = item.strip()
                    if item:
                        transaction.append(item)
                
                if transaction:
                    self.transactions.append(transaction)
                
                row_count += 1
                if row_count % 1000 == 0:
                    print(f"Processed {row_count} rows...")
        
        print(f"Loaded {len(self.transactions)} transactions")
        
    def get_item_support(self, itemset):
        count = 0
        for transaction in self.transactions:
            transaction_set = set(transaction)
            if itemset.issubset(transaction_set):
                count += 1
        return count
    
    def find_frequent_1_itemsets(self):
        print("Finding frequent 1-itemsets...")
        item_counts = defaultdict(int)
        
        for transaction in self.transactions:
            for item in transaction:
                item_counts[item] += 1
        
        frequent_1_itemsets = {}
        for item, count in item_counts.items():
            if count >= self.min_support:
                frequent_1_itemsets[frozenset([item])] = count
        
        print(f"Found {len(frequent_1_itemsets)} frequent 1-itemsets")
        return frequent_1_itemsets
    
    def generate_candidates(self, frequent_itemsets, k):
        candidates = []
        n = len(frequent_itemsets)
        
        for i in range(n):
            for j in range(i + 1, n):
                union_set = frequent_itemsets[i] | frequent_itemsets[j]
                
                if len(union_set) == k:
                    all_subsets_frequent = True
                    for subset in combinations(union_set, k - 1):
                        subset_frozen = frozenset(subset)
                        if subset_frozen not in frequent_itemsets:
                            all_subsets_frequent = False
                            break
                    
                    if all_subsets_frequent and union_set not in candidates:
                        candidates.append(union_set)
        
        return candidates
    
    def find_frequent_itemsets(self):
        print(f"\nRunning Apriori with minimum support = {self.min_support}")
        print("=" * 60)
        
        frequent_1_itemsets = self.find_frequent_1_itemsets()
        
        if not frequent_1_itemsets:
            print("No frequent 1-itemsets found!")
            return {}
        
        self.frequent_itemsets = {1: frequent_1_itemsets}
        k = 2
        
        while True:
            print(f"\nFinding frequent {k}-itemsets...")
            
            prev_frequent = list(self.frequent_itemsets[k-1].keys())
            
            candidates = self.generate_candidates(prev_frequent, k)
            
            if not candidates:
                print(f"No candidates for {k}-itemsets. Stopping.")
                break
            
            print(f"Generated {len(candidates)} candidates")
            
            frequent_k_itemsets = {}
            for candidate in candidates:
                support = self.get_item_support(candidate)
                if support >= self.min_support:
                    frequent_k_itemsets[candidate] = support
            
            if not frequent_k_itemsets:
                print(f"No frequent {k}-itemsets found. Stopping.")
                break
            
            self.frequent_itemsets[k] = frequent_k_itemsets
            print(f"Found {len(frequent_k_itemsets)} frequent {k}-itemsets")
            
            k += 1
        
        return self.frequent_itemsets
    
    def print_results(self):
        print("\n" + "=" * 60)
        print(f"FREQUENT ITEMSETS (Minimum Support = {self.min_support})")
        print("=" * 60)
        
        total_itemsets = 0
        for k in sorted(self.frequent_itemsets.keys()):
            itemsets = self.frequent_itemsets[k]
            total_itemsets += len(itemsets)
            
            print(f"\nFrequent {k}-itemsets ({len(itemsets)} total):")
            print("-" * 40)
            
            sorted_itemsets = sorted(itemsets.items(), key=lambda x: x[1], reverse=True)
            
            for itemset, support in sorted_itemsets:
                items_str = ", ".join(sorted(list(itemset)))
                print(f"  {{{items_str}}} : {support}")
        
        print(f"\nTotal frequent itemsets found: {total_itemsets}")


def main():
    filename = "SuperCenterDataNew.csv"
    max_rows = 5000
    
    print("Apriori Algorithm Implementation")
    print("=" * 60)
    print(f"Dataset: {filename}")
    print(f"Processing first {max_rows} rows")
    
    support_values = range(3, 11)
    
    for min_support in support_values:
        print(f"\n{'='*80}")
        print(f"RUNNING APRIORI WITH MINIMUM SUPPORT = {min_support}")
        print(f"{'='*80}")
        
        apriori = AprioriAlgorithm(min_support)
        apriori.load_data(filename, max_rows)
        frequent_itemsets = apriori.find_frequent_itemsets()
        apriori.print_results()
        
        print(f"\nCompleted analysis for minimum support = {min_support}")


if __name__ == "__main__":
    main()