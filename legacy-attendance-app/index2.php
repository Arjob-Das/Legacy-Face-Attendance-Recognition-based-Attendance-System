<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/loginpt.py');
$str_output = shell_exec($command_exec);
$data = is_string($str_output) ? json_decode($str_output, true) : null;

echo "<link rel='stylesheet' href='style.css'>";

if (!is_array($data) || isset($data['error']) || empty($data['id'])) {
    echo "<center><h1>Unable to Verify Login</h1></center>";
    exit();
}

$id = (string) $data['id'];
$name = (string) ($data['name'] ?? '');
$total = (string) ($data['total_attendance'] ?? '');
$standing = (string) ($data['standing'] ?? '');
$year = (string) ($data['year'] ?? '');
$starting_yr = (string) ($data['starting_year'] ?? '');
$lst_at_time = (string) ($data['last_attendance_time'] ?? '');

echo "<center>";
echo "<h1> Student Information </h1>";

echo "<img src='Images/" . htmlspecialchars(rawurlencode($id), ENT_QUOTES, 'UTF-8') . ".jpg' alt='Student Image'>";
echo "<br>";
echo "ID : " . htmlspecialchars($id, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Name : " . htmlspecialchars($name, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Total Attendance : " . htmlspecialchars($total, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Standing : " . htmlspecialchars($standing, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Year : " . htmlspecialchars($year, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Starting Year : " . htmlspecialchars($starting_yr, ENT_QUOTES, 'UTF-8');
echo "<br>";
echo "Last Attendance Time : " . htmlspecialchars($lst_at_time, ENT_QUOTES, 'UTF-8');
echo "<br> <br> <br>";
echo "<a href='attendance.php' class='my-btn' target='_blank' rel='noopener noreferrer'>Give Attendance</a>";
echo "</center>";
?>
