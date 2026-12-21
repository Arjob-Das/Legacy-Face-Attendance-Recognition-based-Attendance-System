<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Information Viewer</title>
    <link rel="stylesheet" href="style4.css">
    <link rel="stylesheet" href="style3.css">
</head>
<body>
    <form method="post" action="<?php echo htmlspecialchars($_SERVER['PHP_SELF'], ENT_QUOTES, 'UTF-8'); ?>">
        <h1>Student Information Viewer</h1>
        <label for="studid">Enter Student ID:</label>
        <input type="text" id="studid" name="studid" pattern="[A-Za-z0-9_-]+" required>
        <input type="submit" name="sub" value="SUBMIT">
    </form>

<?php
if (isset($_POST['sub'])) {
    $id = trim($_POST["studid"] ?? '');
    echo "<center>";
    if (!preg_match('/^[A-Za-z0-9_-]+$/', $id)) {
        echo "<h2 style='color: red;'>Error: Invalid Student ID.</h2>";
        echo "</center>";
        exit();
    }

    $python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
    $command_exec = escapeshellarg($python_bin) . " " . escapeshellarg(__DIR__ . "/studentview.py") . " " . escapeshellarg($id);
    $str_output = shell_exec($command_exec);

    $data = is_string($str_output) ? json_decode($str_output, true) : null;

    if (!is_array($data) || isset($data['error'])) {
        echo "<h2 style='color: red;'>Error: Student with ID " . htmlspecialchars($id, ENT_QUOTES, 'UTF-8') . " not found.</h2>";
    } else {
        $student_id = (string) ($data['id'] ?? $id);
        $name = (string) ($data['name'] ?? '');
        $total = (string) ($data['total_attendance'] ?? '');
        $standing = (string) ($data['standing'] ?? '');
        $major = (string) ($data['major'] ?? '');
        $year = (string) ($data['year'] ?? '');
        $starting_yr = (string) ($data['starting_year'] ?? '');
        $lst_at_time = (string) ($data['last_attendance_time'] ?? '');

        echo "<h2>Student Profile</h2>";
        echo "<img src='Images/" . htmlspecialchars(rawurlencode($student_id), ENT_QUOTES, 'UTF-8') . ".jpg' alt='Student Image' style='max-width: 200px; border-radius: 10px;'>";
        echo "<br><br>";
        echo "<strong>ID:</strong> " . htmlspecialchars($student_id, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Name:</strong> " . htmlspecialchars($name, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Total Attendance:</strong> " . htmlspecialchars($total, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Major:</strong> " . htmlspecialchars($major, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Standing:</strong> " . htmlspecialchars($standing, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Year:</strong> " . htmlspecialchars($year, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Starting Year:</strong> " . htmlspecialchars($starting_yr, ENT_QUOTES, 'UTF-8');
        echo "<br>";
        echo "<strong>Last Attendance Time:</strong> " . htmlspecialchars($lst_at_time, ENT_QUOTES, 'UTF-8');
    }
    echo "</center>";
}
?>
</body>
</html>
