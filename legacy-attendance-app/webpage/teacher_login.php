<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/logintch.py');
$str_output = shell_exec($command_exec);
$data = is_string($str_output) ? json_decode($str_output, true) : null;

if (!is_array($data) || isset($data['error']) || empty($data['id'])) {
    echo "<center>";
    echo "<link rel='stylesheet' href='style.css'>";
    exit("<h1>Unable to Verify Login</h1></center>");
}

$id = (string) $data['id'];
$name = (string) ($data['name'] ?? '');
$total = (string) ($data['total_attendance'] ?? '');
$assigned_class = (string) ($data['assigned_class'] ?? '');
$dept = (string) ($data['department'] ?? '');
$year = (string) ($data['year'] ?? '');
$starting_yr = (string) ($data['starting_year'] ?? '');
$lst_at_time = (string) ($data['last_attendance_time'] ?? '');

echo "<link rel='stylesheet' href='style3.css'>";
echo "<center>";
echo "<h1> Teacher Information </h1>";

echo "<img src='ImagesT/" . htmlspecialchars(rawurlencode($id), ENT_QUOTES, 'UTF-8') . ".jpg' alt='Teacher Image'>";
echo "<br>";
echo "ID : " . htmlspecialchars($id, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Name : " . htmlspecialchars($name, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Total Attendance : " . htmlspecialchars($total, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Department : " . htmlspecialchars($dept, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Assigned Class : " . htmlspecialchars($assigned_class, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Year : " . htmlspecialchars($year, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Starting Year : " . htmlspecialchars($starting_yr, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Last Attendance Time : " . htmlspecialchars($lst_at_time, ENT_QUOTES, 'UTF-8');
echo "<br> <br> <br>";
echo "<a href='attendanceT.php' class='my-btn' rel='noopener noreferrer'>Give Attendance</a>";
echo "<a href='student_viewer.php' class='my-btn' target='_blank' rel='noopener noreferrer'>View Student Info</a>";
echo "</center>";
?>
