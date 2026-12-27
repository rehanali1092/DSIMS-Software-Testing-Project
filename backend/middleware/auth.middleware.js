const jwt = require("jsonwebtoken");
const Student = require("../models/students.model");
const Admin = require("../models/admins.model");
const TokenBlacklist = require("../models/tokenBlacklist.model");

const protect = async (req, res, next) => {
  try {
    const authHeader = req.headers.authorization;

    if (!authHeader || !authHeader.startsWith("Bearer ")) {
      return res.status(401).json({ message: "Not authorized." });
    }

    const token = authHeader.split(" ")[1];

    // ✅ NEW: Check blacklist first
    const blacklisted = await TokenBlacklist.findOne({ token });
    if (blacklisted) {
      return res.status(401).json({ message: "Token invalidated. Please log in again." });
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    const isStudent = decoded.role === "student";
    const model = isStudent ? Student : Admin;
    const account = await model.findById(decoded.user_id)
      .select("name email role status campus_id department_id is_email_verified")
      .lean();

    if (!account || account.status !== "active" || (isStudent && !account.is_email_verified)) {
      return res.status(403).json({ message: "Account is no longer eligible to access this service." });
    }

    req.user = {
      ...decoded,
      name: account.name,
      email: account.email,
      role: isStudent ? "student" : account.role,
      campus_id: String(account.campus_id),
      department_id: account.department_id ? String(account.department_id) : null,
    };
    req.token = token;   // ✅ Pass token to next handler (for logout)
    next();
  } catch (error) {
    res.status(401).json({ message: "Invalid or expired token." });
  }
};

module.exports = protect;