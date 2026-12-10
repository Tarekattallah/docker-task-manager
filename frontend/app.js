
const API_URL = "/api/tasks";

let tasks = [];
let currentFilter = "all";

const taskForm = document.getElementById("task-form");
const taskInput = document.getElementById("task-input");
const taskList = document.getElementById("task-list");


// API Helper

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        cache: "no-store",
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));

        throw new Error(
            error.error || `Request failed: ${response.status}`
        );
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}


// Load Tasks

async function loadTasks() {
    try {
        tasks = await apiRequest(API_URL);
        renderTasks();

    } catch (error) {
        showError(error);
    }
}


// Create Task

async function addTask(title) {
    try {
        await apiRequest(API_URL, {
            method: "POST",
            body: JSON.stringify({ title })
        });

        await loadTasks();
        return true;

    } catch (error) {
        showError(error);
        return false;
    }
}


// Update Task

async function editTask(id) {
    const task = tasks.find(task => task.id === id);

    if (!task) return;

    const newTitle = prompt("Edit task:", task.title);

    if (!newTitle || !newTitle.trim()) return;

    if (newTitle.trim().length > 200) {
        alert("Task title must not exceed 200 characters.");
        return;
    }

    try {
        await apiRequest(`${API_URL}/${id}`, {
            method: "PUT",
            body: JSON.stringify({
                title: newTitle.trim()
            })
        });

        await loadTasks();

    } catch (error) {
        showError(error);
    }
}


// Toggle Task

async function toggleTask(id) {
    try {
        await apiRequest(`${API_URL}/${id}/toggle`, {
            method: "PATCH"
        });

        await loadTasks();

    } catch (error) {
        showError(error);
    }
}


// Delete Task

async function deleteTask(id) {
    if (!confirm("Delete this task?")) return;

    try {
        await apiRequest(`${API_URL}/${id}`, {
            method: "DELETE"
        });

        await loadTasks();

    } catch (error) {
        showError(error);
    }
}


// Create Button

function createButton(label, className, handler) {
    const button = document.createElement("button");

    button.textContent = label;
    button.className = className;

    button.addEventListener("click", handler);

    return button;
}


// Render Tasks

function renderTasks() {
    taskList.replaceChildren();

    const filteredTasks = tasks.filter(task => {
        if (currentFilter === "pending") {
            return !task.completed;
        }

        if (currentFilter === "completed") {
            return task.completed;
        }

        return true;
    });

    if (filteredTasks.length === 0) {
        const empty = document.createElement("li");

        empty.className = "empty";
        empty.textContent = "No tasks found.";

        taskList.appendChild(empty);
    }

    filteredTasks.forEach(task => {
        const li = document.createElement("li");

        li.className = task.completed
            ? "task done"
            : "task";

        const title = document.createElement("span");

        title.className = "task-title";
        title.textContent = task.title;

        const actions = document.createElement("div");

        actions.className = "actions";

        actions.append(
            createButton(
                task.completed ? "Undo" : "Done",
                "toggle",
                () => toggleTask(task.id)
            ),

            createButton(
                "Edit",
                "edit",
                () => editTask(task.id)
            ),

            createButton(
                "Delete",
                "delete",
                () => deleteTask(task.id)
            )
        );

        li.append(title, actions);

        taskList.appendChild(li);
    });

    updateStats();
}


// Update Statistics

function updateStats() {
    document.getElementById("total").textContent =
        tasks.length;

    document.getElementById("pending").textContent =
        tasks.filter(task => !task.completed).length;

    document.getElementById("completed").textContent =
        tasks.filter(task => task.completed).length;
}


// Error Handling

function showError(error) {
    console.error(error);
    alert(error.message || "Something went wrong.");
}


// Form Event

taskForm.addEventListener("submit", async event => {
    event.preventDefault();

    const title = taskInput.value.trim();

    if (!title) return;

    const submitButton = taskForm.querySelector(
        'button[type="submit"]'
    );

    submitButton.disabled = true;

    try {
        const success = await addTask(title);

        if (success) {
            taskInput.value = "";
        }

    } finally {
        submitButton.disabled = false;
    }
});


// Filter Events

document.querySelectorAll(".filter").forEach(button => {
    button.addEventListener("click", () => {

        document.querySelectorAll(".filter").forEach(item => {
            item.classList.remove("active");
        });

        button.classList.add("active");

        currentFilter = button.dataset.filter;

        renderTasks();
    });
});


// Initialize Application

loadTasks();
