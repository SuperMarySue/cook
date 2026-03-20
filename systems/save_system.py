import json
import os

class SaveSystem:
    def __init__(self):
        self.save_file = 'savegame.json'
        
    def save(self, data):
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存失败: {e}")
            return False
            
    def load(self):
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载失败: {e}")
        return None
        
    def has_save(self):
        return os.path.exists(self.save_file)
        
    def delete_save(self):
        if os.path.exists(self.save_file):
            os.remove(self.save_file)
