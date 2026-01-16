#!/usr/bin/env /appl/soft/bio/biopython/gcc_11.3.0/3.10.6_sqlite/bin/python3
"""
Finnish Slang analyser
"""

import sys
import os

class SlangAnalyzer:
    def __init__(self):
        self.paradigms = {
            'N': {  # Nouns
                'Nom': '',
                'Gen': 'n',
                'Par': 'a',
                'Ine': 'ssa',
                'Ela': 'sta',
                'Ill': 'an',
                'Ade': 'lla',
                'Abl': 'lta',
                'All': 'lle',
                'Ess': 'na',
                'Tra': 'ksi'
            },
            'V': {  # Verbs
                'Inf1': '',
                'Inf2': 'kse',
                'Inf3': 'malla',
                'Prs+Sg1': 'n',
                'Prs+Sg2': 't',
                'Prs+Sg3': '',
                'Prs+Pl1': 'mme',
                'Prs+Pl2': 'tte',
                'Prs+Pl3': 'vat',
                'Pst+Sg1': 'in',
                'Pst+Sg3': 'i',
                'Pst+Pl3': 'ivat'
            },
            'ADJ': {  # Adjectives
                'Nom': '',
                'Gen': 'n',
                'Par': 'a',
                'Ine': 'ssa',
                'Ela': 'sta',
                'Cmp': 'mpi',
                'Sup': 'in'
            },
            'INTERJ': {}  # Interjections are typically uninflected
        }

        # Dictionary
        self.dictionary = self.load_dictionary()

    def load_dictionary(self, filename="slang_dict.txt"):
        """Load the dictionary from file"""
        dictionary = {}
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    parts = line.split('\t')
                    if len(parts) >= 3:
                        slang = parts[0].strip()
                        lemma = parts[1].strip()
                        pos = parts[2].strip()
                        dictionary[slang] = (lemma, pos)
                        # Debug: print loaded entries
                        # print(f"Loaded: {slang} -> {lemma} ({pos})")
        else:
            # Fallback minimal dictionary
            dictionary = {
                'leffa': ('elokuva', 'N'),
                'telkkari': ('televisio', 'N'),
                'duuni': ('työ', 'N'),
                'bemari': ('auto', 'N'),
                'fisu': ('raha', 'N'),
                'stadi': ('Helsinki', 'N'),
                'säätää': ('tehdä', 'V'),
                'tsägätä': ('ymmärtää', 'V'),
                'kiva': ('hauska', 'ADJ'),
                'skarppi': ('terävä', 'ADJ'),
                'noni': ('okei', 'INTERJ')
            }
            print(f"Note: Using built-in dictionary. Create '{filename}' for custom words.")
        return dictionary

    def inflect_word(self, base_word, pos, form):
        """Create inflected form from base word"""
        if pos not in self.paradigms or form not in self.paradigms[pos]:
            return base_word

        ending = self.paradigms[pos][form]

        # Finnish phonological rules
        if pos == 'V':
            if base_word.endswith('ää'):
                if ending in ['n', 't', 'mme', 'tte']:
                    return base_word[:-2] + 'd' + ending
                elif ending in ['in', 'i', 'ivat']:
                    return base_word[:-2] + 's' + ending
            elif base_word.endswith('ata'):
                if ending in ['n', 't']:
                    return base_word[:-3] + 'aa' + ending

        return base_word + ending

    def generate_all_forms(self):
        """Generate all possible inflected forms"""
        all_forms = {}

        for slang, (lemma, pos) in self.dictionary.items():
            if pos not in self.paradigms:
                # print(f"Warning: Unknown POS tag '{pos}' for word '{slang}'. Skipping.")
                continue
            for form_tag, ending in self.paradigms[pos].items():
                surface_form = self.inflect_word(slang, pos, form_tag)
                analysis = f"{lemma}+{pos}+SLANG+{form_tag}"
                all_forms[surface_form] = analysis

        return all_forms

    def analyze(self, word):
        """Analyze a word"""
        # Direct match in dictionary
        if word in self.dictionary:
            lemma, pos = self.dictionary[word]
            # For uninflected POS like INTERJ, use base form
            if pos in ['INTERJ']:
                return f"{lemma}+{pos}+SLANG"
            return f"{lemma}+{pos}+SLANG+Nom"

        # Check generated forms
        all_forms = self.generate_all_forms()
        if word in all_forms:
            return all_forms[word]

        # Not found
        return f"{word}+?"

    def interactive_mode(self):
        """Interactive command-line interface"""
        print("=== Finnish Slang Analyzer ===")
        print("Enter words to analyze (one per line)")
        print("Commands: 'quit', 'dict', 'forms', 'stats'")
        print("=" * 30)

        all_forms = self.generate_all_forms()

        while True:
            try:
                word = input("> ").strip()

                if word.lower() == 'quit':
                    break
                elif word.lower() == 'dict':
                    print(f"\nDictionary ({len(self.dictionary)} entries):")
                    for slang, (lemma, pos) in list(self.dictionary.items())[:20]:
                        print(f"  {slang:15} -> {lemma:20} ({pos})")
                    if len(self.dictionary) > 20:
                        print(f"  ... and {len(self.dictionary) - 20} more")
                    print()
                    continue
                elif word.lower() == 'forms':
                    print(f"\nTotal inflected forms: {len(all_forms)}")
                    for form, analysis in list(all_forms.items())[:15]:
                        print(f"  {form:20} -> {analysis}")
                    if len(all_forms) > 15:
                        print(f"  ... and {len(all_forms) - 15} more")
                    print()
                    continue
                elif word.lower() == 'stats':
                    print(f"\nStatistics:")
                    print(f"  Dictionary entries: {len(self.dictionary)}")
                    print(f"  Generated forms: {len(all_forms)}")
                    pos_counts = {}
                    for _, pos in self.dictionary.values():
                        pos_counts[pos] = pos_counts.get(pos, 0) + 1
                    for pos, count in pos_counts.items():
                        print(f"  {pos}: {count} words")
                    print()
                    continue

                result = self.analyze(word)
                print(f"{word}\t{result}")

            except EOFError:
                print("\nExiting...")
                break
            except KeyboardInterrupt:
                print("\nExiting...")
                break

    def batch_mode(self, input_file, output_file):
        """Process a file batch"""
        if not os.path.exists(input_file):
            print(f"Error: Input file '{input_file}' not found.")
            return

        all_forms = self.generate_all_forms()
        processed = 0

        with open(input_file, 'r', encoding='utf-8') as f_in, \
             open(output_file, 'w', encoding='utf-8') as f_out:

            for line_num, line in enumerate(f_in, 1):
                word = line.strip()
                if word:
                    result = self.analyze(word)
                    f_out.write(f"{word}\t{result}\n")
                    processed += 1

        print(f"Processed {processed} words from '{input_file}' -> '{output_file}'")

def main():
    analyzer = SlangAnalyzer()

    # Simple argument parsing (without Colab-specific filters)
    if len(sys.argv) == 1:
        analyzer.interactive_mode()
    elif len(sys.argv) == 2:
        # Single word analysis
        word = sys.argv[1]
        result = analyzer.analyze(word)
        print(f"{word}\t{result}")
    elif len(sys.argv) == 3:
        # Batch mode
        analyzer.batch_mode(sys.argv[1], sys.argv[2])
    else:
        print("Usage:")
        print("  python slang_analyzer.py                    # Interactive mode")
        print("  python slang_analyzer.py <word>            # Analyze one word")
        print("  python slang_analyzer.py <input> <output>  # Batch processing")
        print("\nExample:")
        print("  python slang_analyzer.py 'leffa'")
        print("  python slang_analyzer.py words.txt results.txt")

if __name__ == "__main__":
    main()
