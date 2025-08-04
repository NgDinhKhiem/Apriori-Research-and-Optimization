import csv
from collections import defaultdict
from itertools import combinations
import time


class PracticalApriori:
    def __init__(self, min_support, max_items=None):
        self.min_support = min_support
        self.max_items = max_items
        self.transactions = []
        self.frequent_itemsets = {}
        self.item_counts = defaultdict(int)
        
    def load_data(self, filename, max_rows=None):
        print(f"Loading data from {filename}...")
        self.transactions = []
        self.item_counts = defaultdict(int)
        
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
                        self.item_counts[item] += 1
                
                if transaction:
                    self.transactions.append(transaction)
                
                row_count += 1
                if row_count % 1000 == 0:
                    print(f"Processed {row_count} rows...")
        
        print(f"Loaded {len(self.transactions)} transactions")
        print(f"Found {len(self.item_counts)} unique items")
        
        # Keep only top items if specified
        if self.max_items and len(self.item_counts) > self.max_items:
            print(f"Limiting to top {self.max_items} most frequent items...")
            
            top_items = sorted(self.item_counts.items(), key=lambda x: x[1], reverse=True)[:self.max_items]
            top_item_set = set(item for item, count in top_items)
            
            filtered_transactions = []
            for transaction in self.transactions:
                filtered_transaction = [item for item in transaction if item in top_item_set]
                if filtered_transaction:
                    filtered_transactions.append(filtered_transaction)
            
            self.transactions = filtered_transactions
            
            filtered_item_counts = defaultdict(int)
            for item, count in top_items:
                filtered_item_counts[item] = count
            self.item_counts = filtered_item_counts
            
            print(f"Filtered to {len(self.item_counts)} items and {len(self.transactions)} transactions")
        
    def get_itemset_support(self, itemset):
        count = 0
        itemset_set = set(itemset)
        for transaction in self.transactions:
            transaction_set = set(transaction)
            if itemset_set.issubset(transaction_set):
                count += 1
        return count
    
    def find_frequent_1_itemsets(self):
        print("Finding frequent 1-itemsets...")
        
        frequent_1_itemsets = {}
        for item, count in self.item_counts.items():
            if count >= self.min_support:
                frequent_1_itemsets[frozenset([item])] = count
        
        print(f"Found {len(frequent_1_itemsets)} frequent 1-itemsets")
        return frequent_1_itemsets
    
    def generate_candidates(self, frequent_itemsets, k):
        candidates = set()
        n = len(frequent_itemsets)
        
        for i in range(n):
            for j in range(i + 1, n):
                union_set = frequent_itemsets[i] | frequent_itemsets[j]
                
                if len(union_set) == k:
                    candidates.add(union_set)
        
        return list(candidates)
    
    def find_frequent_itemsets(self):
        print(f"\nRunning Apriori with minimum support = {self.min_support}")
        print("=" * 60)
        
        start_time = time.time()
        
        frequent_1_itemsets = self.find_frequent_1_itemsets()
        
        if not frequent_1_itemsets:
            print("No frequent 1-itemsets found!")
            return {}
        
        self.frequent_itemsets = {1: frequent_1_itemsets}
        k = 2
        
        while k <= 4:
            print(f"\nFinding frequent {k}-itemsets...")
            
            prev_frequent = list(self.frequent_itemsets[k-1].keys())
            
            if len(prev_frequent) < 2:
                print(f"Not enough frequent {k-1}-itemsets to generate {k}-itemsets. Stopping.")
                break
            
            candidates = self.generate_candidates(prev_frequent, k)
            
            if not candidates:
                print(f"No candidates for {k}-itemsets. Stopping.")
                break
            
            print(f"Generated {len(candidates)} candidates")
            
            frequent_k_itemsets = {}
            for i, candidate in enumerate(candidates):
                if i % 50 == 0 and i > 0:
                    print(f"  Processed {i}/{len(candidates)} candidates...")
                
                support = self.get_itemset_support(candidate)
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
    
    def print_results(self, max_items_per_size=15):
        print("\n" + "=" * 70)
        print(f"FREQUENT ITEMSETS (Minimum Support = {self.min_support})")
        print("=" * 70)
        
        total_itemsets = 0
        for k in sorted(self.frequent_itemsets.keys()):
            itemsets = self.frequent_itemsets[k]
            total_itemsets += len(itemsets)
            
            print(f"\nFrequent {k}-itemsets ({len(itemsets)} total):")
            print("-" * 50)
            
            sorted_itemsets = sorted(itemsets.items(), key=lambda x: x[1], reverse=True)
            
            for i, (itemset, support) in enumerate(sorted_itemsets[:max_items_per_size]):
                items_str = ", ".join(sorted(list(itemset)))
                print(f"  {{{items_str}}} : {support}")
            
            if len(sorted_itemsets) > max_items_per_size:
                print(f"  ... and {len(sorted_itemsets) - max_items_per_size} more")
        
        print(f"\nTotal frequent itemsets found: {total_itemsets}")


def run_analysis_for_support(min_support, filename="SuperCenterDataNew.csv", max_rows=5000, max_items=100):
    print(f"\n{'='*80}")
    print(f"APRIORI ANALYSIS - MINIMUM SUPPORT = {min_support}")
    print(f"{'='*80}")
    
    apriori = PracticalApriori(min_support, max_items)
    apriori.load_data(filename, max_rows)
    frequent_itemsets = apriori.find_frequent_itemsets()
    apriori.print_results()
    
    return apriori


def main():
    filename = "SuperCenterDataNew.csv"
    max_rows = 5000
    max_items = 100
    
    print("Practical Apriori Algorithm Implementation")
    print("=" * 70)
    print(f"Dataset: {filename}")
    print(f"Processing first {max_rows} rows")
    print(f"Limiting to top {max_items} most frequent items")
    
    support_values = [3, 4, 5, 6, 7, 8, 9, 10]
    
    results_summary = {}
    
    for min_support in support_values:
        try:
            apriori = run_analysis_for_support(min_support, filename, max_rows, max_items)
            
            # Collect stats
            total_itemsets = sum(len(itemsets) for itemsets in apriori.frequent_itemsets.values())
            max_size = max(apriori.frequent_itemsets.keys()) if apriori.frequent_itemsets else 0
            
            results_summary[min_support] = {
                'total_itemsets': total_itemsets,
                'max_size': max_size,
                'by_size': {k: len(v) for k, v in apriori.frequent_itemsets.items()}
            }
            
            print(f"\nCompleted analysis for minimum support = {min_support}")
            
        except Exception as e:
            print(f"Error with minimum support {min_support}: {e}")
            results_summary[min_support] = {'error': str(e)}
    
    # Print summary
    print(f"\n{'='*80}")
    print("COMPREHENSIVE SUMMARY OF RESULTS")
    print(f"{'='*80}")
    print(f"Dataset: {filename} (first {max_rows} rows, top {max_items} items)")
    print("-" * 80)
    print(f"{'Support':<8} {'Total':<8} {'Max Size':<10} {'1-sets':<8} {'2-sets':<8} {'3-sets':<8} {'4-sets':<8}")
    print("-" * 80)
    
    for support in support_values:
        if 'error' not in results_summary[support]:
            result = results_summary[support]
            by_size = result['by_size']
            print(f"{support:<8} {result['total_itemsets']:<8} {result['max_size']:<10} "
                  f"{by_size.get(1, 0):<8} {by_size.get(2, 0):<8} "
                  f"{by_size.get(3, 0):<8} {by_size.get(4, 0):<8}")
        else:
            print(f"{support:<8} ERROR: {results_summary[support]['error']}")


if __name__ == "__main__":
    main()