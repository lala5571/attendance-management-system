function updateLabel() {
    const role = document.getElementById('roleSelect').value;
    const label = document.getElementById('regLabel');
    const input = document.getElementById('regInput');

    if (role === "admin") {
        label.textContent = "Admin ID";
        input.placeholder = "Enter Admin ID";
    } else if (role === "teacher") {
        label.textContent = "Teacher ID";
        input.placeholder = "Enter Teacher ID";
    } else if (role === "student") {
        label.textContent = "Registration Number";
        input.placeholder = "Enter Registration Number";
    } else {
        label.textContent = "User ID";
        input.placeholder = "Enter ID";
    }
}
