
// ==========================================
// LIBRATRACK FRONTEND
// ==========================================


// Store books received from Python

let allBooks = [];


// ==========================================
// CURRENT DATE
// ==========================================

const today = new Date();

document.getElementById("current-date").textContent =
    today.toLocaleDateString("en-IN", {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric"
    });


// ==========================================
// PAGE NAVIGATION
// ==========================================

const navigationLinks = document.querySelectorAll(".nav-link");

const dashboardView = document.getElementById("dashboard-view");
const booksView = document.getElementById("books-view");
const pageTitle = document.getElementById("page-title");
const membersView = document.getElementById("members-view");
const issueView = document.getElementById("issue-view");
const overdueView = document.getElementById("overdue-view");

navigationLinks.forEach(link => {
    link.addEventListener("click", function(event) {
        event.preventDefault();

        const page = this.dataset.page;

        navigationLinks.forEach(nav => nav.classList.remove("active"));
        this.classList.add("active");

        dashboardView.hidden = page !== "dashboard";
        booksView.hidden = page !== "books";
        membersView.hidden = page !== "members";
        issueView.hidden = page !== "issue";
        overdueView.hidden = page !== "overdue";
        if (page === "dashboard") {
            pageTitle.textContent = "Dashboard";
            loadDashboard();

        } else if (page === "books") {
            pageTitle.textContent = "All Books";
            loadBooks();

        } else if (page === "members") {
            pageTitle.textContent = "Members";
            loadMembers();
        } else if (page === "issue") {
            pageTitle.textContent = "Issue & Return";
            loadTransactionOptions();
        } else if (page === "overdue") {
            pageTitle.textContent = "Overdue Books";
            loadOverdueBooks();
        } else {
            alert("This section is coming soon!");
        }
    });
});


// ==========================================
// LOAD DASHBOARD
// ==========================================

async function loadDashboard() {

    try {

        const bookResponse = await fetch("/api/books");
        const memberResponse = await fetch("/api/members");

        if (!bookResponse.ok || !memberResponse.ok) {
            throw new Error("Could not load library data.");
        }

        const books = await bookResponse.json();
        const members = await memberResponse.json();


        const totalBooks = books.length;
        const totalMembers = members.length;

        const issuedBooks = books.filter(
            book => !book.is_available
        ).length;

        const availableBooks = totalBooks - issuedBooks;


        document.getElementById("total-books").textContent =
            totalBooks;

        document.getElementById("total-members").textContent =
            totalMembers;

        document.getElementById("total-issued").textContent =
            issuedBooks;

        document.getElementById("total-available").textContent =
            availableBooks;


        const container =
            document.getElementById("books-container");

        container.innerHTML = "";

        const recentBooks = books.slice(-6).reverse();

        recentBooks.forEach(book => {

            const card = createBookCard(book);

            container.appendChild(card);

        });

        if (recentBooks.length === 0) {
            container.textContent = "No books found.";
        }

    }

    catch (error) {

        console.error(error);

        document.getElementById("books-container").textContent =
            "Unable to load dashboard data.";

    }

}


// ==========================================
// CREATE A BOOK CARD
// ==========================================

function createBookCard(book) {

    const card = document.createElement("div");

    card.className = "book-card";

    const symbol = document.createElement("div");
    symbol.className = "book-symbol";
    symbol.textContent = "▤";

    const title = document.createElement("h3");
    title.textContent = book.title;

    const author = document.createElement("p");
    author.textContent = "By " + book.author;

    const category = document.createElement("p");
    category.textContent = "Category: " + book.category;

    const bookId = document.createElement("p");
    bookId.textContent = "Book ID: " + book.book_id;

    const status = document.createElement("span");
    status.className = "book-status";

    if (book.is_available) {
        status.textContent = "Available";
    }

    else {
        status.textContent = "Borrowed";
        status.classList.add("borrowed");
    }

    card.appendChild(symbol);
    card.appendChild(title);
    card.appendChild(author);
    card.appendChild(category);
    card.appendChild(bookId);
    card.appendChild(status);

    return card;

}


// ==========================================
// LOAD ALL BOOKS
// ==========================================

async function loadBooks() {

    try {

        const response = await fetch("/api/books");

        if (!response.ok) {
            throw new Error("Unable to fetch books.");
        }

        allBooks = await response.json();

        displayBooks();

    }

    catch (error) {

        console.error(error);

        document.getElementById("all-books-container").textContent =
            "Unable to load books.";

    }

}


// ==========================================
// SEARCH AND FILTER BOOKS
// ==========================================

function displayBooks() {

    const searchText =
        document.getElementById("book-search").value.toLowerCase();

    const filter =
        document.getElementById("book-filter").value;


    const filteredBooks = allBooks.filter(book => {

        const matchesSearch =
            book.title.toLowerCase().includes(searchText) ||
            book.author.toLowerCase().includes(searchText) ||
            book.category.toLowerCase().includes(searchText);

        const matchesFilter =
            filter === "all" ||
            (filter === "available" && book.is_available) ||
            (filter === "borrowed" && !book.is_available);

        return matchesSearch && matchesFilter;

    });


    const container =
        document.getElementById("all-books-container");

    container.innerHTML = "";


    document.getElementById("book-count").textContent =
        "Showing " + filteredBooks.length + " of " +
        allBooks.length + " books";


    if (filteredBooks.length === 0) {

        container.textContent = "No matching books found.";

        return;

    }


    filteredBooks.forEach(book => {

        const card = createBookCard(book);

        container.appendChild(card);

    });

}


// Update results when searching

document.getElementById("book-search")
    .addEventListener("input", displayBooks);


// Update results when filter changes

document.getElementById("book-filter")
    .addEventListener("change", displayBooks);


// ==========================================
// ADD BOOK POPUP
// ==========================================

const modal = document.getElementById("add-book-modal");

const openButton = document.getElementById("open-add-book");

const closeButton = document.getElementById("close-add-book");


openButton.addEventListener("click", function() {

    modal.classList.add("show");

});


closeButton.addEventListener("click", function() {

    modal.classList.remove("show");

});


modal.addEventListener("click", function(event) {

    if (event.target === modal) {
        modal.classList.remove("show");
    }

});


// ==========================================
// SAVE NEW BOOK
// ==========================================

document.getElementById("add-book-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const message = document.getElementById("form-message");

        const newBook = {

            book_id: document.getElementById("new-book-id").value.trim(),

            title: document.getElementById("new-book-title").value.trim(),

            author: document.getElementById("new-book-author").value.trim(),

            category: document.getElementById("new-book-category").value.trim()

        };


        try {

            const response = await fetch("/api/books", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(newBook)

            });


            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message);
            }


            message.textContent = result.message;
            message.className = "form-message success";


            // Clear form

            this.reset();


            // Refresh book list and dashboard

            await loadBooks();
            await loadDashboard();


            // Close popup after successful addition

            modal.classList.remove("show");

        }

        catch (error) {

            message.textContent = error.message;
            message.className = "form-message";

        }

    });


// ==========================================
// INITIAL LOAD
// ==========================================

loadDashboard();
// ==========================================
// MEMBERS MANAGEMENT
// ==========================================

// LOAD ALL MEMBERS
async function loadMembers() {
    try {
        const response = await fetch("/api/members");

        if (!response.ok) {
            throw new Error("Unable to fetch members.");
        }

        const members = await response.json();

        displayMembers(members);

    } catch (error) {
        console.error(error);

        document.getElementById("all-members-container").textContent =
            "Unable to load members.";
    }
}


// DISPLAY MEMBER CARDS
function displayMembers(members) {

    const searchText =
        document.getElementById("member-search").value.toLowerCase();

    const filteredMembers = members.filter(member => {

        return member.name.toLowerCase().includes(searchText) ||
               member.member_id.toLowerCase().includes(searchText);

    });

    const container =
        document.getElementById("all-members-container");

    container.innerHTML = "";

    document.getElementById("member-count").textContent =
        "Showing " + filteredMembers.length +
        " of " + members.length + " members";

    if (filteredMembers.length === 0) {
        container.textContent = "No matching members found.";
        return;
    }

    filteredMembers.forEach(member => {

        const card = document.createElement("div");
        card.className = "book-card member-card";

        const symbol = document.createElement("div");
        symbol.className = "book-symbol";

        symbol.textContent = member.name.charAt(0).toUpperCase();

        const name = document.createElement("h3");
        name.textContent = member.name;

        const memberId = document.createElement("p");
        memberId.textContent = "Member ID: " + member.member_id;

        const borrowed = document.createElement("p");
        borrowed.textContent =
            "Books Borrowed: " + member.total_borrowed;

        card.appendChild(symbol);
        card.appendChild(name);
        card.appendChild(memberId);
        card.appendChild(borrowed);

        container.appendChild(card);

    });
}


// MEMBER SEARCH
document.getElementById("member-search")
    .addEventListener("input", loadMembers);
    // ==========================================
// ADD NEW MEMBER
// ==========================================

const memberModal = document.getElementById("add-member-modal");

const openMemberButton =
    document.getElementById("open-add-member");

const closeMemberButton =
    document.getElementById("close-add-member");


// OPEN POPUP
openMemberButton.addEventListener("click", function() {
    memberModal.classList.add("show");
});


// CLOSE POPUP
closeMemberButton.addEventListener("click", function() {
    memberModal.classList.remove("show");
});


// CLOSE WHEN CLICKING OUTSIDE
memberModal.addEventListener("click", function(event) {
    if (event.target === memberModal) {
        memberModal.classList.remove("show");
    }
});


// REGISTER NEW MEMBER
document.getElementById("add-member-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const message =
            document.getElementById("member-form-message");

        const newMember = {
            member_id: document.getElementById("new-member-id").value.trim(),
            name: document.getElementById("new-member-name").value.trim()
        };

        try {

            const response = await fetch("/api/members", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(newMember)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message);
            }

            message.textContent = result.message;
            message.className = "form-message success";

            this.reset();

            await loadMembers();
            await loadDashboard();

            memberModal.classList.remove("show");

        } catch (error) {

            message.textContent = error.message;
            message.className = "form-message";

        }

    });
    // ==========================================
// ISSUE & RETURN - LOAD DROPDOWNS
// ==========================================

async function loadTransactionOptions() {

    try {

        const bookResponse = await fetch("/api/books");
        const memberResponse = await fetch("/api/members");

        if (!bookResponse.ok || !memberResponse.ok) {
            throw new Error("Unable to load library data.");
        }

        const books = await bookResponse.json();
        const members = await memberResponse.json();

        // BOOK DROPDOWNS

        const issueBookSelect =
            document.getElementById("issue-book-select");

        const returnBookSelect =
            document.getElementById("return-book-select");

        issueBookSelect.innerHTML =
            '<option value="">Choose an available book</option>';

        returnBookSelect.innerHTML =
            '<option value="">Choose a borrowed book</option>';

        books.forEach(book => {

            const option = document.createElement("option");

            option.value = book.book_id;
            option.textContent = book.title + " (" + book.book_id + ")";

            if (book.is_available) {
                issueBookSelect.appendChild(option);
            } else {
                returnBookSelect.appendChild(option);
            }

        });

        // MEMBER DROPDOWNS

        const issueMemberSelect =
            document.getElementById("issue-member-select");

        const returnMemberSelect =
            document.getElementById("return-member-select");

        issueMemberSelect.innerHTML =
            '<option value="">Choose a member</option>';

        returnMemberSelect.innerHTML =
            '<option value="">Choose a member</option>';

        members.forEach(member => {

            const issueOption = document.createElement("option");

            issueOption.value = member.member_id;
            issueOption.textContent =
                member.name + " (" + member.member_id + ")";

            issueMemberSelect.appendChild(issueOption);

            const returnOption = document.createElement("option");

            returnOption.value = member.member_id;
            returnOption.textContent =
                member.name + " (" + member.member_id + ")";

            returnMemberSelect.appendChild(returnOption);

        });

    } catch (error) {

        console.error(error);

        document.getElementById("issue-message").textContent =
            "Unable to load books and members.";

    }
}

// ==========================================
// ISSUE A BOOK
// ==========================================

document.getElementById("issue-book-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const message = document.getElementById("issue-message");

        const transaction = {
            book_id: document.getElementById("issue-book-select").value,
            member_id: document.getElementById("issue-member-select").value
        };

        try {

            const response = await fetch("/api/issue", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(transaction)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message);
            }

            message.textContent =
                result.message + " Due date: " + result.due_date;

            message.className = "form-message success";

            this.reset();

            await loadTransactionOptions();
            await loadDashboard();
            await loadBooks();
            await loadMembers();

        } catch (error) {

            message.textContent = error.message;
            message.className = "form-message";

        }
    });


// ==========================================
// RETURN A BOOK
// ==========================================

document.getElementById("return-book-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const message = document.getElementById("return-message");

        const transaction = {
            book_id: document.getElementById("return-book-select").value,
            member_id: document.getElementById("return-member-select").value
        };

        try {

            const response = await fetch("/api/return", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(transaction)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message);
            }

            message.textContent =
                result.message +
                " Late days: " + result.late_days +
                " | Fine: Rs. " + result.fine;

            message.className = "form-message success";

            this.reset();

            await loadTransactionOptions();
            await loadDashboard();
            await loadBooks();
            await loadMembers();

        } catch (error) {

            message.textContent = error.message;
            message.className = "form-message";

        }
    });

// ==========================================
// OVERDUE BOOKS MANAGEMENT
// ==========================================

async function loadOverdueBooks() {

    try {

        const response = await fetch("/api/overdue");

        if (!response.ok) {
            throw new Error("Unable to fetch overdue books.");
        }

        const overdueBooks = await response.json();

        // CALCULATE STATISTICS

        const totalBooks = overdueBooks.length;

        const totalFines = overdueBooks.reduce(
            (total, book) => total + book.fine,
            0
        );

        document.getElementById("overdue-total").textContent =
            totalBooks;

        document.getElementById("overdue-fines").textContent =
            "₹" + totalFines;

        // DISPLAY OVERDUE BOOKS

        const container =
            document.getElementById("overdue-container");

        container.innerHTML = "";

        if (totalBooks === 0) {

            container.textContent =
                "No overdue books. Your library is all caught up!";

            return;
        }

        overdueBooks.forEach(book => {

            const card = document.createElement("div");
            card.className = "book-card overdue-card";

            const symbol = document.createElement("div");
            symbol.className = "book-symbol";
            symbol.textContent = "⚠";

            const title = document.createElement("h3");
            title.textContent = book.title;

            const author = document.createElement("p");
            author.textContent = "By " + book.author;

            const bookId = document.createElement("p");
            bookId.textContent = "Book ID: " + book.book_id;

            const member = document.createElement("p");
            member.textContent =
                "Borrowed by: " + book.member_name;

            const memberId = document.createElement("p");
            memberId.textContent =
                "Member ID: " + book.member_id;

            const dueDate = document.createElement("p");
            dueDate.textContent =
                "Due Date: " + book.due_date;

            const lateDays = document.createElement("p");
            lateDays.textContent =
                "Late by: " + book.late_days + " days";

            const fine = document.createElement("span");
            fine.className = "book-status borrowed";
            fine.textContent = "Fine: ₹" + book.fine;

            card.appendChild(symbol);
            card.appendChild(title);
            card.appendChild(author);
            card.appendChild(bookId);
            card.appendChild(member);
            card.appendChild(memberId);
            card.appendChild(dueDate);
            card.appendChild(lateDays);
            card.appendChild(fine);

            container.appendChild(card);

        });

    } catch (error) {

        console.error(error);

        document.getElementById("overdue-container").textContent =
            "Unable to load overdue books.";

    }
}
