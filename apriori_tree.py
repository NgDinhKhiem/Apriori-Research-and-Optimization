import csv
import os
import time
from collections import defaultdict

class TreeNode:
    def __init__(self, item, parent):
        self.item = item
        self.count = 1
        self.parent = parent
        self.children = {}
        self.link = None

    def increment(self, count=1):
        self.count += count


class DPSTreeApriori:
    def export_results_to_file(self, output_dir="fp_output", filename_prefix="fp_growth_support"):
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, f"{filename_prefix}_{self.min_support}.csv")

        with open(output_file, "w", newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Itemset Size", "Itemset", "Support"])

            for itemset, support in sorted(self.frequent_patterns.items(), key=lambda x: (len(x[0]), -x[1])):
                size = len(itemset)
                itemset_str = ", ".join(sorted(itemset))
                writer.writerow([size, itemset_str, support])

        print(f"Exported results to {output_file}")

    def __init__(self, min_support):
        self.min_support = min_support
        self.transactions = []
        self.frequent_patterns = {}

    def load_data(self, filename, max_rows=None):
        print(f"Loading data from {filename}...")
        self.transactions = []

        with open(filename, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            for i, row in enumerate(csv_reader):
                if max_rows and i >= max_rows:
                    break
                transaction = [item.strip() for item in row if item.strip()]
                if transaction:
                    self.transactions.append(transaction)
                if i % 1000 == 0 and i > 0:
                    print(f"Processed {i} rows...")

        print(f"Loaded {len(self.transactions)} transactions")

    def build_fp_tree(self, transactions):
        item_counts = defaultdict(int)
        for transaction in transactions:
            for item in transaction:
                item_counts[item] += 1

        frequent_items = {item for item, count in item_counts.items() if count >= self.min_support}
        if not frequent_items:
            return None, None

        header_table = {item: [item_counts[item], None] for item in frequent_items}
        root = TreeNode(None, None)

        for transaction in transactions:
            sorted_items = sorted(
                [item for item in transaction if item in frequent_items],
                key=lambda item: item_counts[item],
                reverse=True
            )
            self.insert_tree(sorted_items, root, header_table)

        return root, header_table

    def insert_tree(self, items, node, header_table):
        if not items:
            return

        first = items[0]
        if first in node.children:
            node.children[first].increment()
        else:
            new_node = TreeNode(first, node)
            node.children[first] = new_node

            if header_table[first][1] is None:
                header_table[first][1] = new_node
            else:
                current = header_table[first][1]
                while current.link:
                    current = current.link
                current.link = new_node

        self.insert_tree(items[1:], node.children[first], header_table)

    def mine_tree(self, header_table, prefix, frequent_patterns, depth=0, pattern_counter=[0], total_estimate=None):
        sorted_items = sorted(header_table.items(), key=lambda x: x[1][0])  # ascending support
        indent = "  " * depth

        for item, (support, node) in sorted_items:
            new_pattern = prefix.copy()
            new_pattern.add(item)
            frequent_patterns[frozenset(new_pattern)] = support
            pattern_counter[0] += 1

            # Debugger
            if pattern_counter[0] % 1000 == 0:
                if total_estimate:
                    print(f"Mined {pattern_counter[0]} / ~{total_estimate} itemsets...")
                else:
                    print(f"Mined {pattern_counter[0]} itemsets...")

            conditional_patterns = []
            while node:
                path = []
                parent = node.parent
                while parent and parent.item:
                    path.append(parent.item)
                    parent = parent.parent
                if path:
                    conditional_patterns.append((path[::-1], node.count))
                node = node.link

            conditional_tree, new_header = self.build_conditional_tree(conditional_patterns)
            if conditional_tree:
                self.mine_tree(new_header, new_pattern, frequent_patterns,
                               depth=depth + 1,
                               pattern_counter=pattern_counter,
                               total_estimate=total_estimate)

    def build_conditional_tree(self, conditional_patterns):
        item_counts = defaultdict(int)
        for path, count in conditional_patterns:
            for item in path:
                item_counts[item] += count

        frequent_items = {item for item, count in item_counts.items() if count >= self.min_support}
        if not frequent_items:
            return None, None

        header_table = {item: [item_counts[item], None] for item in frequent_items}
        root = TreeNode(None, None)

        for path, count in conditional_patterns:
            filtered_path = [item for item in path if item in frequent_items]
            filtered_path.sort(key=lambda item: item_counts[item], reverse=True)
            self.insert_tree_conditional(filtered_path, root, header_table, count)

        return root, header_table

    def insert_tree_conditional(self, items, node, header_table, count):
        if not items:
            return

        first = items[0]
        if first in node.children:
            node.children[first].increment(count)
        else:
            new_node = TreeNode(first, node)
            new_node.count = count
            node.children[first] = new_node

            if header_table[first][1] is None:
                header_table[first][1] = new_node
            else:
                current = header_table[first][1]
                while current.link:
                    current = current.link
                current.link = new_node

        self.insert_tree_conditional(items[1:], node.children[first], header_table, count)

    def run(self):
        print(f"\nRunning FP-Growth with minimum support = {self.min_support}")
        print("=" * 60)
        start = time.time()

        tree, header_table = self.build_fp_tree(self.transactions)
        if not tree:
            print("No frequent itemsets found.")
            return {}

        self.frequent_patterns = {}

        estimated_total = sum([1 for _ in header_table]) * 1000  # Rough estimate
        print(f"Estimated ~{estimated_total} itemsets will be mined")
        self.mine_tree(header_table, set(), self.frequent_patterns, estimated_total)

        end = time.time()
        print(f"Found {len(self.frequent_patterns)} frequent itemsets in {end - start:.2f} seconds")
        return self.frequent_patterns

    def print_results(self, max_items=10):
        print("\nFREQUENT ITEMSETS")
        print("=" * 60)
        sorted_patterns = sorted(self.frequent_patterns.items(), key=lambda x: (len(x[0]), -x[1]))

        grouped = defaultdict(list)
        for pattern, support in sorted_patterns:
            grouped[len(pattern)].append((pattern, support))

        for k in sorted(grouped.keys()):
            print(f"\n{k}-itemsets ({len(grouped[k])} total):")
            for i, (itemset, support) in enumerate(grouped[k][:max_items]):
                items_str = ", ".join(sorted(itemset))
                print(f"  {{{items_str}}} : {support}")
            if len(grouped[k]) > max_items:
                print(f"  ... and {len(grouped[k]) - max_items} more")


def run_fp_growth_analysis(min_support, filename="SuperCenterDataNew.csv", max_rows=5000):
    print(f"\n{'='*80}")
    print(f"RUNNING FP-GROWTH WITH MINIMUM SUPPORT = {min_support}")
    print(f"{'='*80}")

    fpgrowth = DPSTreeApriori(min_support)
    fpgrowth.load_data(filename, max_rows)
    frequent_itemsets = fpgrowth.run()
    fpgrowth.print_results()
    fpgrowth.export_results_to_file()
    return fpgrowth


def main():
    filename = "SuperCenterDataNew.csv"
    max_rows = 36882

    print("FP-Growth Frequent Pattern Mining")
    print("=" * 60)
    print(f"Dataset: {filename}")
    print(f"Processing first {max_rows} rows")

    support_values = range(3, 11)
    results = {}

    for min_support in support_values:
        try:
            fpgrowth = run_fp_growth_analysis(min_support, filename, max_rows)
            results[min_support] = len(fpgrowth.frequent_patterns)
            print(f"\nCompleted analysis for minimum support = {min_support}")
        except Exception as e:
            print(f"Error at support {min_support}: {e}")

    print(f"\n{'='*80}")
    print("SUMMARY OF FP-GROWTH RESULTS")
    print(f"{'='*80}")
    for support, count in results.items():
        print(f"Minimum Support {support}: Found {count} itemsets")


if __name__ == "__main__":
    main()