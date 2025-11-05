# YOUR PROJECT TITLE: Personal Finance
## Video Demo:  https://youtu.be/NjceaimV44A
### Description:

#### 1. Why I Make This Website?
In modern society, personal finance management is really important. I want to make it easy and simple to manage personal finance.

#### 2. What does my website do?
It helps user keep track income sources, expenses and savings.

#### 3. How does it work and how do I make it?

##### Reuse things from Problems Set 9
- register, login (both backend and frontend)
- static templates (except from script.js)

##### Database
* TABLE:
    - users
    - income
    - expenses
    - funds
    - savings
    - remaining_money

##### Income page
- I create an income input field including name, amount and date
    - If user input fully above things -> INSERT INTO income and UPDATE remaining_money

- Display all of income sources in a table (ORDER BY year, month, day)

- User can delete income (Before deleting, UPDATE remaining_money)

- I create another date input field for showing a income table based on date
    - If user input day, month, year -> income table
    - If user input month, year -> income table (ORDER BY day)
    - If user input year -> income table (ORDER BY month, day)
    - User can delete income source in this page (Before deleting, UPDATE remaining_money)

##### Expenses page
- I create an expense input field including name, amount and date
    - If user input fully above things -> INSERT INTO expenses and UPDATE remaining_money

- Display all of expenses in a table (ORDER BY year, month, day)

- User can delete expenses (Before deleting, UPDATE remaining_money)

- I create another expenses table showing expenses that have not been catagorized
    - User is able to catagorize them

- I create another date input field for showing a expenses table based on date
    - If user input day, month, year -> expenses table
    - If user input month, year -> expenses table (ORDER BY day)
    - If user input year -> expenses table (ORDER BY month, day)
    - User can delete expenses in this page (Before deleting, UPDATE remaining_money)

##### Saving funds page
- I create an saving fund input field including name, target and date
    - If user input fully above things -> INSERT INTO funds

- Display all of funds in a table (ORDER BY year, month, day)

- User can delete funds (Before deleting, DELETE savings in this fund, UPDATE remaining_money)
    - There's reconfirmation alert

- After adding funds, user can add savings
    - User can see their remaining money
    - I create a saving input field including amount, select funds, date
        - If input all above things -> INSERT INTO savings, UPDATE progress of fund, UPDATE remaing_money

- Display all of expenses in a table (ORDER BY year, month, day)

- I create another date input field for showing a savings table based on date
    - If user input day, month, year -> savings table
    - If user input month, year -> savings table (ORDER BY day)
    - If user input year -> savings table (ORDER BY month, day)
    - User can delete savings in this page (Before deleting, UPDATE remaining_money)

##### Hompage
- Display a dashboard for current month
    - Total income
    - Total expenses
    - Total remaining money 

- Display the progress of saving funds
    - name
    - target
    - progress bar

- I create another date input field for showing a dashborad based on date
    - User must input month, year 