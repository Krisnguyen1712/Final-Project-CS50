// Toggle button for all income sources table
function toggle_all_income_table() {
    let button0 = document.querySelector('#show_hide_button0');
    if (button0.innerHTML === "Hide") {
        button0.innerHTML = "Show";
    }
    else {
        button0.innerHTML = "Hide";
    }
    let table = document.querySelector('#all_income_table');
    table.classList.toggle("hidden");
  }

  document.addEventListener('DOMContentLoaded', function(){
    document.querySelector('#show_hide_button0').onclick = toggle_all_income_table;
})

// Toggle button for all expense table
function toggle_all_expenses_table() {
    let button1 = document.querySelector('#show_hide_button1');
    if (button1.innerHTML === "Hide") {
        button1.innerHTML = "Show";
    }
    else {
        button1.innerHTML = "Hide";
    }

    let table = document.querySelector('#all_expenses_table');
    table.classList.toggle("hidden");
  }

  document.addEventListener('DOMContentLoaded', function(){
    document.querySelector('#show_hide_button1').onclick = toggle_all_expenses_table;
})

// Toggle button for all saving funds table
function toggle_all_saving_funds_table() {
    let button2 = document.querySelector('#show_hide_button2');
    if (button2.innerHTML === "Hide") {
        button2.innerHTML = "Show";
    }
    else {
        button2.innerHTML = "Hide";
    }
    let table = document.querySelector('#all_saving_funds_table');
    table.classList.toggle("hidden");
  }

  document.addEventListener('DOMContentLoaded', function(){
    document.querySelector('#show_hide_button2').onclick = toggle_all_saving_funds_table;
})

// Reconfirmation alert for delete funds button
function delete_funds_reconfirmation() {
    if (!confirm("Deleting fund will delete all your savings. Are you sure?")) {
        // If cancel, does not submit that form to server
        return false;
    }
  }
  document.addEventListener('DOMContentLoaded', function(){
    document.querySelector('#delete_fund').onclick = delete_funds_reconfirmation;
})

// Toggle button for all savings table
function toggle_all_savings_table() {
    let button3 = document.querySelector('#show_hide_button3');
    if (button3.innerHTML === "Hide") {
        button3.innerHTML = "Show";
    }
    else {
        button3.innerHTML = "Hide";
    }
    let table = document.querySelector('#all_savings_table');
    table.classList.toggle("hidden");
  }

  document.addEventListener('DOMContentLoaded', function(){
    document.querySelector('#show_hide_button3').onclick = toggle_all_savings_table;
})

