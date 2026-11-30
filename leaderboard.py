import json

class Leaderboard:
    FILE_PATH = "leaderboard.json"

    @staticmethod
    def load():
        try:
            with open(Leaderboard.FILE_PATH, "r") as file:
                data = json.load(file)
                if not data:
                    data = Leaderboard.get_default_leaderboard()
                    Leaderboard.save(data)
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            data = Leaderboard.get_default_leaderboard()
            Leaderboard.save(data)
            return data
    @staticmethod
    def save(data):
        with open(Leaderboard.FILE_PATH, "w") as file:
            json.dump(data, file, indent=4)

    @staticmethod
    def update(username, time):
        leaderboard = Leaderboard.load()
        leaderboard.append({"username": username, "time": time})
        leaderboard.sort(key=lambda x: x["time"])
        Leaderboard.save(leaderboard)

    @staticmethod
    def get_default_leaderboard():
        return [
            {"username": "Alice", "time": 131},
            {"username": "Bob", "time": 150},
            {"username": "Charlie", "time": 199},
        ]
