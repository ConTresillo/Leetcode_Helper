import tkinter as tk
from tkinter import messagebox, scrolledtext
from pathlib import Path
import os

from dotenv import load_dotenv
load_dotenv(override=True)

from structure.structure import StructureBuilder, NodeMetadata
from structure.structure_validator import StructureValidator
from structure.semantic_resolver import resolve_intent
from structure.content_materializer import ContentMaterializer


from core.state import StateDB
from core.state_manager import StateManager, StateError
from core.persistence import load_state, save_state

from llm.llm_client import LLMClient
from llm.lecture_generator import LectureGenerator
from llm.practice_generator import PracticeGenerator

STATE_PATH = Path("data/state.json")
WORKSPACE_ROOT = Path("workspace")
AVAILABLE_TOPICS = ["arrays", "stacks", "queues"]

def build_structure(topics):
    b = StructureBuilder()

    root = b.folder(name="workspace")
    topics_folder = b.folder(name="topics", parent_id=root)

    for topic in topics:
        topic_folder = b.folder(name=topic, parent_id=topics_folder)

        b.file(
            name="lecture.md",
            parent_id=topic_folder,
            metadata=NodeMetadata(
                role="reference",
                topic_id=topic,
                writable=True,
            ),
        )

        b.file(
            name="practice.md",
            parent_id=topic_folder,
            metadata=NodeMetadata(
                role="task",
                topic_id=topic,
                writable=True,
            ),
        )

    tree = b.build(root_id=root)
    StructureValidator().validate(tree)
    return tree


class LearningApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Learning System")
        self.root.geometry("1000x650")

        state = load_state(STATE_PATH)
        if state is None:
            state = StateDB()
            state.phase = "choose_topic"

        self.manager = StateManager(state)
        self.structure_tree = build_structure(AVAILABLE_TOPICS)

        self.materializer = ContentMaterializer(
            project_root=WORKSPACE_ROOT
        )

        api_key = os.getenv("GROQ_API_KEY")
        self.llm = LLMClient(
            api_key=api_key,
            model="llama-3.1-8b-instant",
        )

        self.lecture_gen = LectureGenerator(self.llm)
        self.practice_gen = PracticeGenerator(self.llm)

        self.build_ui()
        self.refresh_ui()

    def sync_files(self):
        """
        Sync approved lecture and practice
        to filesystem using structure tree.
        """

        state = self.manager.state
        topic_id = state.current_topic

        if not topic_id:
            return

        topic = state.topics[topic_id]

        for node in self.structure_tree.nodes.values():

            if (
                    node.type != "file"
                    or node.metadata.topic_id != topic_id
            ):
                continue

            intent = resolve_intent(node)

            relative_path = (
                    Path("topics") / topic_id / node.name
            )

            # Lecture
            if (
                    node.metadata.role == "reference"
                    and topic.lecture is not None
            ):
                self.materializer.materialize(
                    intent=intent,
                    relative_path=relative_path,
                    content=topic.lecture.content,
                    granted_approvals={
                        "human_approval",
                        "topic_selected",
                    },
                    action="save",
                    allow_overwrite=True,
                )

            # Practice
            elif (
                    node.metadata.role == "task"
                    and topic.practice_set is not None
            ):
                content = "\n".join(
                    f"- {p}"
                    for p in topic.practice_set.problems
                )

                self.materializer.materialize(
                    intent=intent,
                    relative_path=relative_path,
                    content=content,
                    granted_approvals={
                        "human_approval",
                        "topic_selected",
                    },
                    action="save",
                    allow_overwrite=True,
                )

    # =====================================================
    # UI Layout
    # =====================================================

    def build_ui(self):

        # Top status
        self.info_label = tk.Label(self.root, text="", font=("Arial", 12))
        self.info_label.pack(pady=5)

        # Main content frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left: content display
        self.text_area = scrolledtext.ScrolledText(
            main_frame, width=70
        )
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Right: attempts history (scrollable)
        self.attempt_frame = tk.Frame(main_frame)
        self.attempt_frame.pack(side=tk.RIGHT, fill=tk.Y)

        tk.Label(self.attempt_frame, text="Attempts").pack()

        self.attempt_list = scrolledtext.ScrolledText(
            self.attempt_frame,
            width=30,
            height=25,
            state="disabled"
        )
        self.attempt_list.pack(padx=5, pady=5)

        # Bottom dynamic action frame
        self.action_frame = tk.Frame(self.root)
        self.action_frame.pack(fill=tk.X, pady=10)

    # =====================================================
    # UI Refresh
    # =====================================================

    def refresh_ui(self):

        self.text_area.delete("1.0", tk.END)
        self.attempt_list.config(state="normal")
        self.attempt_list.delete("1.0", tk.END)
        self.attempt_list.config(state="disabled")

        for w in self.action_frame.winfo_children():
            w.destroy()

        phase = self.manager.state.phase
        topic = self.manager.state.current_topic

        self.info_label.config(
            text=f"Phase: {phase} | Topic: {topic}"
        )

        try:

            # -------------------------
            # Choose Topic
            # -------------------------
            if phase == "choose_topic":
                for t in AVAILABLE_TOPICS:
                    tk.Button(
                        self.action_frame,
                        text=t,
                        command=lambda x=t: self.select_topic(x),
                        width=15
                    ).pack(side=tk.LEFT, padx=5)

            # -------------------------
            # Lecture Phase
            # -------------------------
            elif phase == "lecture":
                topic_state = self.manager.require_topic_selected()

                if topic_state.proposed_lecture:
                    self.text_area.insert(
                        tk.END,
                        topic_state.proposed_lecture.content
                    )

                    tk.Button(
                        self.action_frame,
                        text="Approve",
                        command=self.approve_lecture
                    ).pack(side=tk.LEFT, padx=5)

                    tk.Button(
                        self.action_frame,
                        text="Reject",
                        command=self.reject_lecture
                    ).pack(side=tk.LEFT, padx=5)

                else:
                    tk.Button(
                        self.action_frame,
                        text="Generate Lecture",
                        command=self.generate_lecture
                    ).pack()

            # -------------------------
            # Practice Phase
            # -------------------------
            elif phase == "practice":
                topic_state = self.manager.require_topic_selected()

                if topic_state.proposed_practice:
                    content = "\n".join(
                        topic_state.proposed_practice.problems
                    )
                    self.text_area.insert(tk.END, content)

                    tk.Button(
                        self.action_frame,
                        text="Approve",
                        command=self.approve_practice
                    ).pack(side=tk.LEFT, padx=5)

                    tk.Button(
                        self.action_frame,
                        text="Reject",
                        command=self.reject_practice
                    ).pack(side=tk.LEFT, padx=5)

                else:
                    tk.Button(
                        self.action_frame,
                        text="Generate Practice",
                        command=self.generate_practice
                    ).pack()

            # -------------------------
            # Attempt Phase
            # -------------------------
            elif phase == "attempt":

                topic_state = self.manager.require_topic_selected()

                # Compact form
                form = tk.Frame(self.action_frame)
                form.pack()

                tk.Label(form, text="Problem").grid(row=0, column=0)
                self.problem_entry = tk.Entry(form, width=20)
                self.problem_entry.grid(row=0, column=1, padx=5)

                tk.Label(form, text="Code").grid(row=1, column=0)
                self.code_box = scrolledtext.ScrolledText(
                    form,
                    width=40,
                    height=4
                )
                self.code_box.grid(row=1, column=1, padx=5)

                tk.Button(
                    form,
                    text="Submit",
                    command=self.submit_attempt
                ).grid(row=2, column=1, pady=5)

                tk.Button(
                    self.action_frame,
                    text="Move to Reflection",
                    command=self.move_to_reflection
                ).pack(pady=5)

                # Attempt history
                if topic_state.attempts:
                    self.attempt_list.config(state="normal")
                    for a in topic_state.attempts:
                        self.attempt_list.insert(
                            tk.END,
                            f"{a.problem_id}\n"
                        )
                    self.attempt_list.config(state="disabled")

            # -------------------------
            # Reflection Phase
            # -------------------------
            elif phase == "reflection":

                if self.manager.can_complete_topic():
                    tk.Button(
                        self.action_frame,
                        text="Complete Topic",
                        command=self.complete_topic,
                        width=20
                    ).pack()

            # -------------------------
            # Completed
            # -------------------------
            elif phase == "completed":
                self.text_area.insert(
                    tk.END,
                    "All topics completed."
                )

        except StateError as e:
            messagebox.showerror("State Error", str(e))

    # =====================================================
    # Actions
    # =====================================================

    def select_topic(self, topic):
        self.manager.select_topic(topic)
        self.save_and_refresh()

    def generate_lecture(self):
        topic = self.manager.require_topic_selected()
        content = self.lecture_gen.generate(topic=topic.topic_id)
        self.manager.set_proposed_lecture(content)
        self.refresh_ui()

    def approve_lecture(self):
        self.manager.approve_lecture()
        self.sync_files()
        self.save_and_refresh()

    def reject_lecture(self):
        self.manager.reject_lecture()
        self.refresh_ui()

    def generate_practice(self):
        topic = self.manager.require_topic_selected()
        problems = self.practice_gen.generate(topic=topic.topic_id)
        self.manager.set_proposed_practice(problems)
        self.refresh_ui()

    def approve_practice(self):
        self.manager.approve_practice()
        self.sync_files()
        self.save_and_refresh()

    def reject_practice(self):
        self.manager.reject_practice()
        self.refresh_ui()

    def submit_attempt(self):
        try:
            problem_id = self.problem_entry.get().strip()
            code = self.code_box.get("1.0", tk.END).strip()

            if not problem_id or not code:
                messagebox.showerror(
                    "Error",
                    "Problem and code required."
                )
                return

            self.manager.add_attempt(
                problem_id=problem_id,
                code=code,
                notes=None,
            )

            save_state(self.manager.state, STATE_PATH)

            self.problem_entry.delete(0, tk.END)
            self.code_box.delete("1.0", tk.END)

            self.refresh_ui()

        except StateError as e:
            messagebox.showerror("State Error", str(e))

    def move_to_reflection(self):
        self.manager.move_to_reflection()
        self.save_and_refresh()

    def complete_topic(self):
        self.manager.complete_topic()
        self.save_and_refresh()

    def save_and_refresh(self):
        save_state(self.manager.state, STATE_PATH)
        self.refresh_ui()


if __name__ == "__main__":
    root = tk.Tk()
    app = LearningApp(root)
    root.mainloop()
