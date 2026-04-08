import { useState, useEffect} from "react";
import api from "./api";
import './App.css'

function App() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [isLoggedIn, setIsLoggedIn] = useState(
    !!localStorage.getItem("token")
  );

  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");

  const login = async () => {
    try {
      const res = await api.post("token/", {
        username,
        password,
      });

      localStorage.setItem("token", res.data.access);
      setIsLoggedIn(true);
    } catch (err) {
      console.log(err);
      alert("Login failed");
    }
  };

  // 🔹 FETCH TASKS
  const fetchTasks = async () => {
    try {
      const res = await api.get("tasks/");
      setTasks(res.data);
    } catch (err) {
      console.log(err);
    }
  };

  // 🔹 ADD TASK
  const addTask = async (e) => {
    e.preventDefault();

    try {
      const res = await api.post("tasks/", { title });
      setTasks([...tasks, res.data]);
      setTitle("");
    } catch (err) {
      console.log(err);
    }
  };

  // 🔹 DELETE TASK
  const deleteTask = async (id) => {
    try {
      await api.delete(`tasks/${id}/`);
      setTasks(tasks.filter((t) => t.id !== id));
    } catch (err) {
      console.log(err);
    }
  };

  // 🔹 TOGGLE TASK
  const toggleTask = async (task) => {
    try {
      const res = await api.put(`tasks/${task.id}/`, {
        ...task,
        completed: !task.completed,
      });

      setTasks(
        tasks.map((t) => (t.id === task.id ? res.data : t))
      );
    } catch (err) {
      console.log(err);
    }
  };

  // 🔹 LOAD TASKS WHEN LOGGED IN
  useEffect(() => {
    if (isLoggedIn) {
      fetchTasks();
    }
  }, [isLoggedIn]);

  // ✅ CORRECT PLACE (outside login)
  if (isLoggedIn) {
    return (
  <div>
    <h2>Your Tasks</h2>

    <button onClick={() => {
      localStorage.removeItem("token");
      setIsLoggedIn(false);
    }}>
      Logout
    </button>

    <form onSubmit={addTask}>
      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="New task"
      />
      <button>Add</button>
    </form>

    <ul>
      {tasks.map((task) => (
        <li key={task.id}>
          <span
            onClick={() => toggleTask(task)}
            style={{
              cursor: "pointer",
              textDecoration: task.completed ? "line-through" : "none",
            }}
          >
            {task.title}
          </span>

          <button onClick={() => deleteTask(task.id)}>❌</button>
        </li>
      ))}
    </ul>
  </div>
);
  }

  return (
    <div>
      <h1>Login</h1>

      <input
        placeholder="username"
        onChange={(e) => setUsername(e.target.value)}
      />

      <input
        type="password"
        placeholder="password"
        onChange={(e) => setPassword(e.target.value)}
      />

      <button onClick={login}>Login</button>
    </div>
  );
}

export default App;