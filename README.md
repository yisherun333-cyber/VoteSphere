 
VoteSphere

A tool for setting up and voting in polls, along with commenting on polls to express views, was created as part of my CS50 Web Programming with Python and JavaScript final project.

The idea for VoteSphere arose from my recollection of a process for electing a school president. Whilst deciding on what to create for my project I recognised that developing an online tool for setting up and voting in polls could allow people to easily set up elections, as well as asking questions and gathering opinions.

Whilst contemplating how to utilise such a tool, I recognised that it could be used for many purposes. For instance, students could use VoteSphere to gather opinions on various topics and make decisions for a group, rather than just producing something for a piece of coursework. I wanted to create something which could be of real use to people.

As mentioned above, I called my new system VoteSphere. Alongside allowing users to set up and vote in polls I also wanted to provide tools which enabled people to communicate with each other.

Overview

People can both set up and vote in polls using VoteSphere. After voting they can then look at poll results and add comments to express their views or comment on polls. Users can also favourite polls for future reference. Alerts can also be sent to users, and each user can access their own area, called a dashboard, to see details relating to their use of VoteSphere.

Whilst most online poll tools simply gather responses to polls, I wanted to go further than this. Providing extra facilities allowed me to create a system where people could both share and discuss their views and remain informed about VoteSphere.

Features

User Accounts

Users can set up an account and then log onto VoteSphere. User specific accounts enable voting, commenting and favouriting to be linked to individuals.

Users can also access their own dashboard to see details of their use of VoteSphere.

Setting up and Browsing Polls

Users can set up their own polls by specifying a question and options for responses. Polls can then be grouped under specific categories to aid searching for polls relating to specific areas.

The home page provides general information about VoteSphere. Users can browse polls and open these polls to see further details.

Voting

I wanted to provide users with multiple options for voting in polls. Consequently, VoteSphere allows users to vote in three different ways:

Single option: Users pick one option from a list of options.

Multiple options: Users can select more than one option where permitted.

Ranking: Users rank options in order of preference.

I added the ranking facility to provide a novel approach, as most online polls only allow users to select a single response. Ranking lets users specify their preferred order, for example stating their top and second preference.

Poll Results

Once users have voted in a poll they can then look at the results. For each poll option, VoteSphere provides details of how many votes were cast for that option, along with percentage information.

Graphical representations are also provided to assist in analysing poll results.

Comments

Whilst VoteSphere identifies which options users vote for, it does not always show why people make certain choices. To overcome this limitation I added functionality which allows users to add comments to explain their voting decisions and to comment on polls.

This facilitates discussion between users and helps people to understand the reasoning for others' voting choices.

Favourites

Users can favourite polls to save them for later, avoiding the need to re-search for polls which they wish to revisit.

Alerts

VoteSphere provides alerts to notify users of relevant events occurring on the system. This avoids the need for users to constantly visit various areas of VoteSphere to check for updates.

Reporting

Users can also use VoteSphere to report on content which they feel should be highlighted for further investigation.

User Area and Poll Groupings

As explained above, users can access their own user area to see details of their use of VoteSphere. Polls can also be grouped together, facilitating easy browsing.

Distinctiveness and Complexity

VoteSphere is more than a basic online polling website. I wanted to develop a system that allows people not only to create polls and vote, but also to discuss opinions, save polls, and receive notifications about relevant activity. Bringing these facilities together makes VoteSphere useful for group decisions, school elections, and gathering opinions.

One of the main features that makes VoteSphere distinctive is its support for three different voting methods: single choice, multiple choice, and ranked choice. Each method requires different voting logic. For example, single-choice voting records one selected option, multiple-choice voting allows several selections, and ranked-choice voting records the order of a user's preferences. The application must handle these different responses correctly when calculating and displaying results.

The project is also technically complex because it combines several parts of web development. Django handles the server-side logic, URL routing, user authentication, and communication with the database. The database stores information about users, polls, options, votes, comments, bookmarks, and notifications. I also used database constraints and validation to help maintain data consistency and prevent duplicate voting.

Another important part is the connection between the back end and the front end. JavaScript supports interactive features, while Chart.js is used to present voting results in graphical form. The application also provides user-specific dashboards, notifications, and bookmarking facilities.

Developing VoteSphere required bringing these different components together so that they work as one application. Through this project, I learned how to design database relationships, implement different voting methods, manage user interactions, and connect front-end and back-end functionality.



Tools

Various tools were used to construct VoteSphere:

Python: For implementing VoteSphere functionality.

Django: As the back-end for VoteSphere. Django manages VoteSphere functionality, maps URLs, interacts with a database and handles user logins. It also provides web page views.

HTML: To define web pages.

CSS: To define how web pages appear.

JavaScript: To support front-end functionality.

SQLite: As the database during VoteSphere development.

Git and GitHub: For managing versions of, and storing, VoteSphere source code.

Structure

VoteSphere utilises the standard structure for Django projects. Specific files and directories are used to manage different elements of VoteSphere:

"manage.py" holds commands and launches VoteSphere's development server.

"polls/" holds VoteSphere application code, amongst other things.

"templates/" holds HTML files defining web pages.

"templates/polls/" defines web pages for the VoteSphere home page, list of polls, individual polls, poll setup, user area and alerts.

"templates/registration/" defines web pages for logging on to, and setting up, user accounts.

"static/" holds static VoteSphere resources, such as style sheets and JavaScript code.

"static/css/" holds style sheet files for VoteSphere.

"static/js/" holds JavaScript files for supporting VoteSphere's front-end.

"db.sqlite3" holds the local database.

Running VoteSphere

To run VoteSphere on your own computer, you should:

1. Download or clone VoteSphere source code from its GitHub site.

2. Open a terminal window in the folder containing the "manage.py" file, which controls VoteSphere.

3. Ensure that Python and any necessary software packages are installed on your computer.

4. Run database migrations by entering the following command in the terminal:

python manage.py migrate

Then launch VoteSphere's development server using:

python manage.py runserver

Finally, open the address given in the terminal in your web browser.

VoteSphere will then be available for use.

Other Potential Applications Within Schools

As noted above, thinking about how VoteSphere could be used led me to recognise other potential applications for this system within schools.

For instance, students could use VoteSphere to both vote in school elections and comment on school related issues. Groups of students and classes could also use VoteSphere to gather opinions on specific topics or suggestions.

I believe that systems similar to VoteSphere could provide a structured method for gathering opinions and encourage students to become involved in making decisions relating to their school.

Whilst VoteSphere was developed as part of my CS50 Web project, I wanted to make sure that my concept went beyond this. Ideally, I hope that systems like VoteSphere could be used in schools and other groups and communities to provide a straightforward means for people to communicate their views and collectively decide upon courses of action.

In Summary

I was able to transform an idea generated from my own experience at school into a functioning web-based system. Throughout doing so I learnt how to integrate a range of facilities to form a unified system.

Importantly, I was able to create something which I believe has wider practical applications beyond those relating solely to education.

VoteSphere Video

Below is a video showing some of the key facilities of VoteSphere, including setting up polls, voting and viewing poll results, along with other system facilities.

[https://youtu.be/VwIIHGbBnss?si=fXKZwp5Dk71YUv17]
