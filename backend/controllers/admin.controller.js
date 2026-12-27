const Student = require("../models/students.model");
const Notification = require("../models/notifications.model");

/* ==============================
   GET PENDING STUDENTS
============================== */
const getPendingStudents = async (req, res) => {
  try {
    const user = req.user;

    const filters = {
      status: "pending",
      is_email_verified: true
    };

    if (user.role === "department_admin") {
      filters.campus_id = user.campus_id;
      filters.department_id = user.department_id;
    } else if (user.role === "management") {
      filters.campus_id = user.campus_id;
    }

    const page = parseInt(req.query.page) || 1;
    const limit = Math.min(parseInt(req.query.limit) || 20, 100);
    const skip = (page - 1) * limit;

    const [students, total] = await Promise.all([
      Student.find(filters)
        .select("name email student_id campus_id department_id semester")
        .populate("campus_id", "name")
        .populate("department_id", "name")
        .skip(skip)
        .limit(limit)
        .lean(),
      Student.countDocuments(filters)
    ]);

    res.json({
      page,
      limit,
      total,
      totalPages: Math.ceil(total / limit),
      count: students.length,
      students
    });
  } catch (error) {
    console.error("Get pending students error:", error);
    res.status(500).json({ message: error.message });
  }
};

const findRegistrationForDecision = async (req, res) => {
  const { campus_id, department_id, role } = req.user;
  if (role !== "department_admin" || !campus_id || !department_id) {
    res.status(403).json({ message: "Only scoped department admins may decide registrations." });
    return null;
  }

  const student = await Student.findById(req.params.student_id);
  if (!student) {
    res.status(404).json({ message: "Student not found." });
    return null;
  }

  if (String(student.campus_id) !== String(campus_id) ||
      String(student.department_id) !== String(department_id)) {
    res.status(403).json({ message: "Student is outside your assigned scope." });
    return null;
  }

  if (student.status !== "pending" || !student.is_email_verified) {
    res.status(400).json({ message: "Only verified pending registrations can be processed." });
    return null;
  }

  return student;
};

const applyRegistrationDecision = async (student, status) => Student.findOneAndUpdate(
  {
    _id: student._id,
    campus_id: student.campus_id,
    department_id: student.department_id,
    status: "pending",
    is_email_verified: true,
  },
  { $set: { status } },
  { returnDocument: "after", runValidators: true }
);

/* ==============================
   APPROVE STUDENT
============================== */
const approveStudent = async (req, res) => {
  try {
    const registration = await findRegistrationForDecision(req, res);
    if (!registration) return;

    const student = await applyRegistrationDecision(registration, "active");
    if (!student) return res.status(409).json({ message: "Registration has already changed." });

    // ✅ NEW: notify student
    await Notification.create({
      recipient_id: student._id,
      recipient_role: "student",
      issue_id: null,
      message: "Your account has been approved. You can now log in and submit issues."
    });

    res.json({
      message: "Student approved successfully.",
      student: {
        _id: student._id,
        name: student.name,
        email: student.email,
        student_id: student.student_id,
        status: student.status
      }
    });
  } catch (error) {
    console.error("Approve student error:", error);
    res.status(500).json({ message: error.message });
  }
};

/* ==============================
   REJECT STUDENT — now requires reason
============================== */
const rejectStudent = async (req, res) => {
  try {
    const { reject_reason } = req.body;
    if (typeof reject_reason !== "string" || reject_reason.trim().length < 20) {
      return res.status(400).json({
        message: "A rejection reason (min 20 characters) is required for accountability."
      });
    }

    const registration = await findRegistrationForDecision(req, res);
    if (!registration) return;

    const student = await applyRegistrationDecision(registration, "suspended");
    if (!student) return res.status(409).json({ message: "Registration has already changed." });

    // ✅ NEW: notify student
    await Notification.create({
      recipient_id: student._id,
      recipient_role: "student",
      issue_id: null,
      message: `Your registration was rejected. Reason: ${reject_reason.trim()}`
    });

    res.json({
      message: "Student rejected.",
      student_id: student._id,
      reason: reject_reason.trim()
    });
  } catch (error) {
    console.error("Reject student error:", error);
    res.status(500).json({ message: error.message });
  }
};

module.exports = {
  getPendingStudents,
  approveStudent,
  rejectStudent
};