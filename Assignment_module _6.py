


import json
import os
import random
from datetime import datetime
from typing import List, Optional

TASKS_FILE = "tasks.json"


class Task:
    def __init__(self, task_id: int, title: str, description: str, created_at: str):
        self.id = task_id
        self.title = title
        self.description = description
        self.created_at = created_at

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            task_id=data.get("id"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            created_at=data.get("created_at", ""),
        )


class TaskManager:
    def __init__(self, filepath: str = TASKS_FILE):
        self.filepath = filepath
        self.tasks: List[Task] = []
        self.load_from_file()

    def load_from_file(self):
        if not os.path.exists(self.filepath):
            # no file yet; start with empty list
            self.tasks = []
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Expecting a list of task dicts
            self.tasks = [Task.from_dict(item) for item in data]
        except json.JSONDecodeError:
            print("Warning: tasks file is corrupted or not valid JSON. Starting with empty task list.")
            self.tasks = []
        except Exception as e:
            print(f"Error loading tasks: {e}")
            self.tasks = []

    def save_to_file(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in self.tasks], f, indent=4, ensure_ascii=False)
            print("Tasks saved successfully.")
        except Exception as e:
            print(f"Error saving tasks: {e}")

    def generate_unique_id(self) -> int:
        # use random to meet 'use a module' requirement; ensure uniqueness
        while True:
            candidate = random.randint(100000, 999999)
            if not any(t.id == candidate for t in self.tasks):
                return candidate

    def add_task(self, title: str, description: str) -> Task:
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        task_id = self.generate_unique_id()
        task = Task(task_id=task_id, title=title.strip(), description=description.strip(), created_at=created_at)
        self.tasks.append(task)
        print("Task added successfully!")
        return task

    def view_tasks(self):
        if not self.tasks:
            print("No tasks found.")
            return
        print("\n=== All Tasks ===")
        for idx, t in enumerate(self.tasks, start=1):
            print(f"{idx}. [ID: {t.id}] {t.title} - {t.description} (created: {t.created_at})")
        print("=================\n")

    def find_task_by_index(self, index: int) -> Task:
        # index is 1-based in UI
        if index < 1 or index > len(self.tasks):
            raise IndexError("Task index out of range.")
        return self.tasks[index - 1]

    def find_task_by_id(self, task_id: int) -> Optional[Task]:
        for t in self.tasks:
            if t.id == task_id:
                return t
        return None

    def update_task(self, index: int, new_title: Optional[str], new_description: Optional[str]) -> Task:
        try:
            task = self.find_task_by_index(index)
            if new_title:
                task.title = new_title.strip()
            if new_description:
                task.description = new_description.strip()
            print("Task updated successfully!")
            return task
        except IndexError as e:
            raise

    def delete_task(self, index: int) -> Task:
        try:
            task = self.find_task_by_index(index)
            removed = self.tasks.pop(index - 1)
            print("Task deleted successfully!")
            return removed
        except IndexError as e:
            raise


def main_menu():
    manager = TaskManager()

    menu = """
===== Student Task Tracker =====
1. Add New Task
2. View All Tasks
3. Update Task
4. Delete Task
5. Exit
Enter choice: """
    while True:
        try:
            choice = input(menu).strip()
            if choice == "1":
                title = input("Task Title: ").strip()
                description = input("Description: ").strip()
                if not title:
                    print("Title cannot be empty.")
                    continue
                manager.add_task(title=title, description=description)

            elif choice == "2":
                manager.view_tasks()

            elif choice == "3":
                manager.view_tasks()
                if not manager.tasks:
                    continue
                try:
                    idx_raw = input("Enter task number to update (the leftmost number): ").strip()
                    idx = int(idx_raw)
                    new_title = input("New Title (leave empty to keep current): ")
                    new_desc = input("New Description (leave empty to keep current): ")
                    manager.update_task(idx, new_title if new_title.strip() else None, new_desc if new_desc.strip() else None)
                except ValueError:
                    print("Invalid number entered.")
                except IndexError:
                    print("Index out of range.")

            elif choice == "4":
                manager.view_tasks()
                if not manager.tasks:
                    continue
                try:
                    idx_raw = input("Enter task number to delete: ").strip()
                    idx = int(idx_raw)
                    confirm = input("Are you sure you want to delete this task? (y/n): ").strip().lower()
                    if confirm == "y":
                        manager.delete_task(idx)
                    else:
                        print("Delete cancelled.")
                except ValueError:
                    print("Invalid number entered.")
                except IndexError:
                    print("Index out of range.")

            elif choice == "5":
                # Save and exit
                manager.save_to_file()
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Enter 1-5.")

        except KeyboardInterrupt:
            print("\nInterrupted. Saving tasks before exit...")
            manager.save_to_file()
            break


if __name__ == "__main__":
    main_menu()
