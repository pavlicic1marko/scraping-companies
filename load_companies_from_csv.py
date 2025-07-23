import ast


def load_companies(file_path):
    companies = []
    with open(file_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                # Prvi korak: skini spoljašnje navodnike
                outer = ast.literal_eval(line)
                # Drugi korak: parsiraj unutrašnji string u dict
                data = ast.literal_eval(outer)
                if isinstance(data, dict) and 'Name' in data:
                    companies.append(data)
                else:
                    print(f"Skipping non-dict or incomplete line: {line}")
            except Exception as e:
                print(f"Skipping invalid line: {line} ({e})")
    return companies


def print_names(companies, count):
    for i in range(min(count, len(companies))):
        print(companies[i]['Name'])


# Primer korišćenja
if __name__ == '__main__':
    file_path = 'sve_firme.csv'
    companies = load_companies(file_path)

    print_names(companies, 5)  # promeni broj po potrebi