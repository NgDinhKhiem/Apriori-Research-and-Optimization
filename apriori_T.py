import csv
import os
import time
from collections import defaultdict
from itertools import combinations


class TApriori:
    def __init__(self, min_support):
        self.min_support = min_support
        self.transactions = []
        self.item_tid_map = defaultdict(set)
        self.frequent_itemsets = {}

    def load_data(self, filename, max_rows=None):
        print(f"Loading data from {filename}...")
        self.transactions = []
        self.item_tid_map = defaultdict(set)

        with open(filename, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            for tid, row in enumerate(csv_reader):
                if max_rows and tid >= max_rows:
                    break
                transaction = set(item.strip() for item in row if item.strip())
                if transaction:
                    self.transactions.append(transaction)
                    for item in transaction:
                        self.item_tid_map[item].add(tid)

                if tid % 1000 == 0 and tid > 0:
                    print(f"Processed {tid} rows...")

        print(f"Loaded {len(self.transactions)} transactions")

    def get_support_by_tid_intersection(self, items):
        tids = self.item_tid_map[items[0]].copy()
        for item in items[1:]:
            tids &= self.item_tid_map[item]
            if not tids:
                return 0
        return len(tids)

    def generate_frequent_1_itemsets(self):
        freq = {}
        for item, tids in self.item_tid_map.items():
            if len(tids) >= self.min_support:
                freq[frozenset([item])] = len(tids)
        return freq

    def generate_candidates(self, prev_freq_itemsets, k):
        candidates = set()
        prev_itemsets = list(prev_freq_itemsets)
        for i in range(len(prev_itemsets)):
            for j in range(i + 1, len(prev_itemsets)):
                union_set = prev_itemsets[i] | prev_itemsets[j]
                if len(union_set) == k:
                    subsets = combinations(union_set, k - 1)
                    if all(frozenset(s) in prev_freq_itemsets for s in subsets):
                        candidates.add(frozenset(union_set))
        return candidates

    def run(self):
        print(f"\nRunning T-Apriori with min support = {self.min_support}")
        print("=" * 60)
        start = time.time()

        L1 = self.generate_frequent_1_itemsets()
        if not L1:
            print("No frequent 1-itemsets found.")
            return {}

        self.frequent_itemsets = {1: L1}
        k = 2

        while True:
            print(f"\nGenerating frequent {k}-itemsets...")
            prev_freq = self.frequent_itemsets[k - 1]
            candidate_itemsets = self.generate_candidates(prev_freq, k)

            if not candidate_itemsets:
                break

            freq_k = {}
            for idx, candidate in enumerate(candidate_itemsets):
                support = self.get_support_by_tid_intersection(list(candidate))
                if support >= self.min_support:
                    freq_k[candidate] = support

                if idx % 1000 == 0 and idx > 0:
                    print(f"  Processed {idx}/{len(candidate_itemsets)} candidates...")

            if not freq_k:
                break

            self.frequent_itemsets[k] = freq_k
            k += 1

        end = time.time()
        print(f"\nTotal execution time: {end - start:.2f} seconds")
        return self.frequent_itemsets

    def export_results_to_file(self, output_dir="ta_output", filename_prefix="t_apriori_support"):
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, f"{filename_prefix}_{self.min_support}.csv")

        with open(output_file, "w", newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Itemset Size", "Itemset", "Support"])
            for k, itemsets in self.frequent_itemsets.items():
                for itemset, support in sorted(itemsets.items(), key=lambda x: -x[1]):
                    itemset_str = ", ".join(sorted(itemset))
                    writer.writerow([k, itemset_str, support])

        print(f"Exported results to {output_file}")

    def print_results(self, max_items_per_size=10):
        print("\nFREQUENT ITEMSETS")
        print("=" * 60)
        for k in sorted(self.frequent_itemsets):
            itemsets = self.frequent_itemsets[k]
            print(f"\n{k}-itemsets ({len(itemsets)} total):")
            count = 0
            for itemset, support in sorted(itemsets.items(), key=lambda x: -x[1]):
                print(f"  {{{', '.join(sorted(itemset))}}} : {support}")
                count += 1
                if count >= max_items_per_size:
                    break
            if len(itemsets) > max_items_per_size:
                print(f"  ... and {len(itemsets) - max_items_per_size} more")

def run_t_apriori_analysis(min_support, filename="SuperCenterDataNew.csv", max_rows=5000):
    print(f"\n{'='*80}")
    print(f"RUNNING T-APRIORI WITH MINIMUM SUPPORT = {min_support}")
    print(f"{'='*80}")

    tapriori = TApriori(min_support)
    tapriori.load_data(filename, max_rows)
    tapriori.run()
    tapriori.print_results()
    tapriori.export_results_to_file()
    return tapriori

def main():
    filename = "SuperCenterDataNew.csv"
    max_rows = 10000

    print("T-Apriori Frequent Pattern Mining")
    print("=" * 60)
    print(f"Dataset: {filename}")
    print(f"Processing first {max_rows} rows")

    support_values = range(3, 11)
    results = {}

    for min_support in support_values:
        try:
            tapriori = run_t_apriori_analysis(min_support, filename, max_rows)
            total_patterns = sum(len(v) for v in tapriori.frequent_itemsets.values())
            results[min_support] = total_patterns
            print(f"\nCompleted analysis for minimum support = {min_support}")
        except Exception as e:
            print(f"Error at support {min_support}: {e}")

    print(f"\n{'='*80}")
    print("SUMMARY OF T-APRIORI RESULTS")
    print(f"{'='*80}")
    for support, count in results.items():
        print(f"Minimum Support {support}: Found {count} itemsets")

if __name__ == "__main__":
    main()