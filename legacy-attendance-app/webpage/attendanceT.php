<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/teach_face.py');
$str_output = shell_exec($command_exec);
$trimmed = is_string($str_output) ? trim($str_output) : '';

echo "<link rel='stylesheet' href='style3.css'>";
echo "<center>";
echo "<h1> Attendance </h1>";

if ($trimmed === '') {
    echo "<p>Unable to verify face for attendance.</p>";
} else {
    echo "<script>alert('Attendance Updated Successfully')</script>";
    echo "Updated Attendance : " . htmlspecialchars($trimmed, ENT_QUOTES, 'UTF-8');
}

echo "<br><br>";
echo "<a href='teacher_login.php' class='my-btn' rel='noopener noreferrer'>Back to Login</a>";
echo "</center>";
exit();
?>
