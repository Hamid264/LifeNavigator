import csv
from learn_english_with_game.models import Vocabulary

def run():
    file_path = 'english profile vocabularies at c2 level.csv'

    # Define how many words per level
    level_sizes = [25, 30, 35, 40, 45, 50]  # etc., adjust to cover all 3323 words
    level = 1
    count_in_level = 0
    level_index = 0

    with open(file_path, newline='', encoding='utf-8-sig') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for i, row in enumerate(reader):
            # Auto-increment level
            if level_index < len(level_sizes) and count_in_level >= level_sizes[level_index]:
                level += 1
                level_index += 1
                count_in_level = 0

            Vocabulary.objects.create(
                word=row['sense'],         # use 'sense' as word
                definition=row['definition'],
                cefr=row['cefr'],
                example=row['dic_example'],
                level=level
            )
            count_in_level += 1

    print("Import completed!")