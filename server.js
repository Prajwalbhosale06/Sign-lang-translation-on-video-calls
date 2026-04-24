const express = require("express");
const mysql = require("mysql2");
const cors = require("cors");

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// ✅ DB CONNECTION
const db = mysql.createConnection({
  host: "localhost",
  user: "root",
  password: "root123", // Verify this is your password
  database: "form"    // Change this back to 'login' if that's where your table is
});

db.connect(err => {
  if (err) {
    console.log("DB Error:", err);
    return;
  }
  console.log("MySQL Connected ✅");
});

// ================= REGISTER API =================
app.post("/register", (req, res) => {
  // Destructure the names used in your frontend form
  const { fullname, email, username, password } = req.body;

  if (!fullname || !email || !username || !password) {
    return res.json({ message: "All fields required ❌" });
  }

  // UPDATED: Removed 'pass' and 'conf_pass' typos. 
  // Make sure these column names (name, email, username, pass) match your MySQL table
  const sql = `
    INSERT INTO login (name, email, username, pass)
    VALUES (?, ?, ?, ?)
  `;

  // UPDATED: Passing the correct variables
  db.query(sql, [fullname, email, username, password], (err, result) => {
    if (err) {
      console.log("REGISTER ERROR:", err);
      return res.json({ message: "Registration failed ⚠️" });
    }

    res.json({ message: "Account created successfully 🎉" });
  });
});

// ================= LOGIN API =================
app.post("/login", (req, res) => {
  const { username, password } = req.body;

  if (!username || !password) {
    return res.json({ message: "All fields required ❌" });
  }

  const sql = "SELECT * FROM login WHERE username = ? AND pass = ?";

  db.query(sql, [username, password], (err, result) => {
    if (err) {
      console.log("LOGIN ERROR:", err);
      return res.json({ message: "Database error ❌" });
    }

    if (result.length > 0) {
      res.json({ message: "Login successful 🎉" });
    } else {
      res.json({ message: "Invalid username or password ❌" });
    }
  });
});

app.listen(3000, () => {
  console.log("Server running on http://localhost:3000 🚀");
});