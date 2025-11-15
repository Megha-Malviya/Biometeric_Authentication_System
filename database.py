import os
import json

class Database:
    def __init__(self, data_file='users.json'):
        self.data_file = data_file
        self.users = []
        self.load_users()

    def load_users(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.users = data.get('users', [])
            except:
                self.users = []

    def save_users(self):
        data = {'users': self.users}
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=4)

    def add_user(self, name, face_encoding):
        # Convert numpy array to list for JSON serialization
        encoding_list = face_encoding.tolist() if hasattr(face_encoding, 'tolist') else face_encoding

        user = {
            'id': len(self.users) + 1,
            'name': name,
            'face_encoding': encoding_list
        }

        self.users.append(user)
        self.save_users()
        return True

    def get_all_users(self):
        return self.users

    def get_user_by_name(self, name):
        for user in self.users:
            if user['name'] == name:
                return user
        return None

    def close(self):
        self.save_users()
