import csv
from collections import defaultdict
from itertools import combinations
import time


class OptimizedApriori:
    def __init__(self, min_support):
        self.min_support = min_support
        self.transactions = []
        self.frequent_itemsets = {}
        self.item_to_transactions = defaultdict(set)
        
    def load_data(self, filename, max_rows=None):
        print(f"Loading data from {filename}...")
        self.transactions = []
        self.item_to_transactions = defaultdict(set)
        
        with open(filename, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            row_count = 0
            
            for row in csv_reader:
                if max_rows and row_count >= max_rows:
                    break
                    
                transaction = []
                for item in row:
                    item = item.strip()
                    if item:
                        transaction.append(item)
                
                if transaction:
                    transaction_set = set(transaction)
                    self.transactions.append(transaction_set)
                    
                    for item in transaction_set:
                        self.item_to_transactions[item].add(len(self.transactions) - 1)
                
                row_count += 1
                if row_count % 1000 == 0:
                    print(f"Processed {row_count} rows...")
        
        print(f"Loaded {len(self.transactions)} transactions")
        
    def get_itemset_support_optimized(self, itemset):
        if not itemset:
            return 0
            
        itemset_list = list(itemset)
        supporting_transactions = self.item_to_transactions[itemset_list[0]].copy()
        
        for item in itemset_list[1:]:
            supporting_transactions &= self.item_to_transactions[item]
            if not supporting_transactions:
                return 0
        
        return len(supporting_transactions)
    
    def find_frequent_1_itemsets(self):
        print("Finding frequent 1-itemsets...")
        
        frequent_1_itemsets = {}
        for item, transaction_set in self.item_to_transactions.items():
            count = len(transaction_set)
            if count >= self.min_support:
                frequent_1_itemsets[frozenset([item])] = count
        
        print(f"Found {len(frequent_1_itemsets)} frequent 1-itemsets")
        return frequent_1_itemsets
    
    def generate_candidates_optimized(self, frequent_itemsets_list, k):
        candidates = []
        n = len(frequent_itemsets_list)
        
        sorted_itemsets = []
        for itemset in frequent_itemsets_list:
            sorted_itemsets.append(sorted(list(itemset)))
        
        for i in range(n):
            for j in range(i + 1, n):
                itemset_i = sorted_itemsets[i]
                itemset_j = sorted_itemsets[j]
                
                if itemset_i[:-1] == itemset_j[:-1]:
                    candidate = itemset_i + [itemset_j[-1]]
                    candidate_set = frozenset(candidate)
                    all_subsets_frequent = True
                    for item_to_remove in candidate:
                        subset = frozenset(item for item in candidate if item != item_to_remove)
                        if subset not in {frozenset(itemset) for itemset in frequent_itemsets_list}:
                            all_subsets_frequent = False
                            break
                    
                    if all_subsets_frequent:
                        candidates.append(candidate_set)
        
        return candidates
    
    def find_frequent_itemsets(self):
        print(f"\nRunning Optimized Apriori with minimum support = {self.min_support}")
        print("=" * 60)
        
        start_time = time.time()
        
        frequent_1_itemsets = self.find_frequent_1_itemsets()
        
        if not frequent_1_itemsets:
            print("No frequent 1-itemsets found!")
            return {}
        
        self.frequent_itemsets = {1: frequent_1_itemsets}
        k = 2
        
        while k <= 5:
            print(f"\nFinding frequent {k}-itemsets...")
            
            prev_frequent = list(self.frequent_itemsets[k-1].keys())
            
            if len(prev_frequent) < 2:
                print(f"Not enough frequent {k-1}-itemsets to generate {k}-itemsets. Stopping.")
                break
            
            candidates = self.generate_candidates_optimized(prev_frequent, k)
            
            if not candidates:
                print(f"No candidates for {k}-itemsets. Stopping.")
                break
            
            print(f"Generated {len(candidates)} candidates")
            
            frequent_k_itemsets = {}
            for i, candidate in enumerate(candidates):
                if i % 100 == 0 and i > 0:
                    print(f"  Processed {i}/{len(candidates)} candidates...")
                
                support = self.get_itemset_support_optimized(candidate)
                if support >= self.min_support:
                    frequent_k_itemsets[candidate] = support
            
            if not frequent_k_itemsets:
                print(f"No frequent {k}-itemsets found. Stopping.")
                break
            
            self.frequent_itemsets[k] = frequent_k_itemsets
            print(f"Found {len(frequent_k_itemsets)} frequent {k}-itemsets")
            
            k += 1
        
        end_time = time.time()
        print(f"\nTotal execution time: {end_time - start_time:.2f} seconds")
        
        return self.frequent_itemsets
    
    def print_results(self, max_items_per_size=10):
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
            
            for i, (itemset, support) in enumerate(sorted_itemsets[:max_items_per_size]):
                items_str = ", ".join(sorted(list(itemset)))
                print(f"  {{{items_str}}} : {support}")
            
            if len(sorted_itemsets) > max_items_per_size:
                print(f"  ... and {len(sorted_itemsets) - max_items_per_size} more")
        
        print(f"\nTotal frequent itemsets found: {total_itemsets}")


def run_single_analysis(min_support, filename="SuperCenterDataNew.csv", max_rows=5000):
    print(f"\n{'='*80}")
    print(f"RUNNING APRIORI WITH MINIMUM SUPPORT = {min_support}")
    print(f"{'='*80}")
    
    apriori = OptimizedApriori(min_support)
    apriori.load_data(filename, max_rows)
    frequent_itemsets = apriori.find_frequent_itemsets()
    apriori.print_results()
    
    return apriori


def main():
    filename = "SuperCenterDataNew.csv"
    max_rows = 5000
    
    print("Optimized Apriori Algorithm Implementation")
    print("=" * 60)
    print(f"Dataset: {filename}")
    print(f"Processing first {max_rows} rows")
    
    support_values = range(3, 11)
    
    results = {}
    for min_support in support_values:
        try:
            apriori = run_single_analysis(min_support, filename, max_rows)
            results[min_support] = len(apriori.frequent_itemsets)
            print(f"\nCompleted analysis for minimum support = {min_support}")
        except Exception as e:
            print(f"Error with minimum support {min_support}: {e}")
    
    # Summary
    print(f"\n{'='*80}")
    print("SUMMARY OF RESULTS")
    print(f"{'='*80}")
    for support, num_levels in results.items():
        print(f"Minimum Support {support}: Found itemsets up to size {num_levels}")


if __name__ == "__main__":
    main()