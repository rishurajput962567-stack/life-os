import streamlit as st

from ai_planner import suggest_steps
from database import (
    add_goal,
    add_task,
    complete_task,
    get_goals,
    get_reflection,
    get_tasks,
    init_db,
    save_reflection,
    weekly_stats,
)

st.set_page_config(page_title="LIFE OS", page_icon="🧭", layout="wide")
init_db()

st.title("🧭 LIFE OS")
st.caption("One AI. Your Entire Life. — Turn goals into daily action.")

page = st.sidebar.radio(
    "Workspace", ["Overview", "Goals", "Daily Planner", "Weekly Review"]
)

if page == "Overview":
    goals = get_goals()
    tasks = get_tasks()
    completed = sum(1 for task in tasks if task[3])
    first, second, third = st.columns(3)
    first.metric("Active goals", len(goals))
    second.metric("Tasks", len(tasks))
    third.metric("Completed tasks", completed)

    st.subheader("Your focus")
    if goals:
        for goal in goals[:5]:
            st.write(f"🎯 {goal[1]} — {goal[2]}")
    else:
        st.info("Start by adding your first goal in Goals.")

    st.subheader("Your tasks")
    if tasks:
        for task in tasks:
            st.write(("✅ " if task[3] else "⬜ ") + task[1])
    else:
        st.write("No tasks yet. Create a goal to get started.")

elif page == "Goals":
    st.header("Goals")
    with st.form("goal_form"):
        title = st.text_input("What do you want to achieve?")
        category = st.selectbox(
            "Area", ["Study", "Career", "Startup", "Health", "Personal", "Other"]
        )
        deadline = st.date_input("Target date")
        submitted = st.form_submit_button("Create goal")
        if submitted:
            if title.strip():
                goal_id = add_goal(title.strip(), category, str(deadline))
                for step in suggest_steps(title.strip()):
                    add_task(goal_id, step)
                st.success("Goal created and starter tasks added.")
            else:
                st.warning("Please enter a goal.")

    st.subheader("All goals")
    for goal in get_goals():
        with st.expander(f"{goal[1]} · {goal[2]}"):
            st.write(f"Target date: {goal[3]}")
            st.caption(f"Created: {goal[4]}")

elif page == "Daily Planner":
    st.header("Daily Planner")
    goals = get_goals()
    goal_options = {f"{goal[1]} (#{goal[0]})": goal[0] for goal in goals}
    with st.form("task_form"):
        task_title = st.text_input("Add a task")
        selected = st.selectbox("Related goal", ["No goal"] + list(goal_options))
        submitted = st.form_submit_button("Add task")
        if submitted:
            if task_title.strip():
                add_task(goal_options.get(selected), task_title.strip())
                st.success("Task added.")
            else:
                st.warning("Please enter a task.")

    st.subheader("Tasks")
    for task in get_tasks():
        task_id, title, goal_id, done, created = task
        left, right = st.columns([5, 1])
        left.write(("✅ " if done else "⬜ ") + title)
        if right.button("Undo" if done else "Done", key=f"task_{task_id}"):
            complete_task(task_id, not bool(done))
            st.rerun()

else:
    st.header("Weekly Review")
    created, completed = weekly_stats()
    first, second = st.columns(2)
    first.metric("Tasks created this week", created)
    second.metric("Tasks completed this week", completed)

    st.subheader("Reflection")
    existing = get_reflection()
    with st.form("reflection_form"):
        wins = st.text_area("What went well?", value=existing[0] if existing else "")
        improve = st.text_area(
            "What can improve?", value=existing[1] if existing else ""
        )
        next_week = st.text_area(
            "Top priority for next week?", value=existing[2] if existing else ""
        )
        if st.form_submit_button("Save review"):
            save_reflection(wins, improve, next_week)
            st.success("Review saved.")
