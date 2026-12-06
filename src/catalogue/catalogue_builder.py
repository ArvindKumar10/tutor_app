import json

class CatalogBuilder:

    def build(self, parsed_dir):
        catalog = []

        for file in parsed_dir.glob("*.json"):

            with open(file) as f:
                data = json.load(f)

            catalog.append({
                "pdf_name": data['pdf_name'],
                "topic": data["topic"]
            })

        return catalog
    

