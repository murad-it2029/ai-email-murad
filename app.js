const analyzeBtn = document.getElementById("analyzeBtn");
const sampleBtn = document.getElementById("sampleBtn");

const buttonText = document.getElementById("buttonText");
const loader = document.getElementById("loader");

const emptyState = document.getElementById("emptyState");
const results = document.getElementById("results");

const subjectInput = document.getElementById("subject");
const senderInput = document.getElementById("sender");
const recipientInput = document.getElementById("recipient");
const bodyInput = document.getElementById("body");


/* SAMPLE EMAIL */

sampleBtn.addEventListener("click", () => {

    subjectInput.value =
        "Urgent: Project Report Submission and Review Meeting";

    senderInput.value =
        "professor@example.edu";

    recipientInput.value =
        "student@example.com";

    bodyInput.value =
`Hi Rahul,

I hope you're doing well.

Please complete and submit your final AI project report by August 12, 2026 at 11:59 PM.

Also, we will have a project review meeting on August 13 at 3:00 PM in Lab 204.

Please confirm your attendance and make sure your presentation is ready before the meeting.

Best regards,
Dr. Sharma`;

});


/* ANALYZE */

analyzeBtn.addEventListener("click", async () => {

    const subject = subjectInput.value.trim();
    const sender = senderInput.value.trim();
    const recipient = recipientInput.value.trim();
    const body = bodyInput.value.trim();

    if (!body) {

        alert("Please enter an email.");

        return;
    }


    setLoading(true);


    try {

        const response = await fetch("/api/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                subject,
                sender,
                recipient,
                body
            })

        });


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.error || "Something went wrong"
            );

        }


        renderResults(data);

    }

    catch (error) {

        console.error(error);

        alert(
            "AI analysis failed:\n\n" +
            error.message
        );

    }

    finally {

        setLoading(false);

    }

});


/* LOADING */

function setLoading(loading) {

    analyzeBtn.disabled = loading;

    if (loading) {

        buttonText.textContent =
            "Analyzing email...";

        loader.classList.remove("hidden");

    }

    else {

        buttonText.textContent =
            "✨ Analyze with Gemini";

        loader.classList.add("hidden");

    }

}


/* RENDER */

function renderResults(data) {

    emptyState.classList.add("hidden");

    results.classList.remove("hidden");


    const analysis = data.email_analysis;


    /* SUMMARY */

    document.getElementById("summary").textContent =
        analysis.summary;


    /* PRIORITY */

    const priority =
        analysis.priority.level;

    const priorityElement =
        document.getElementById("priorityValue");

    priorityElement.textContent =
        priority;

    priorityElement.style.color =
        getPriorityColor(priority);

    document.getElementById(
        "priorityReason"
    ).textContent =
        `${Math.round(
            analysis.priority.confidence * 100
        )}% confidence — ${analysis.priority.reason}`;


    /* CATEGORY */

    document.getElementById(
        "categoryValue"
    ).textContent =
        formatText(analysis.category);


    /* SECURITY */

    const security =
        data.security_analysis;

    const securityElement =
        document.getElementById("securityValue");

    securityElement.textContent =
        security.classification;

    securityElement.style.color =
        getSecurityColor(
            security.classification
        );

    document.getElementById(
        "securityReason"
    ).textContent =
        `${Math.round(
            security.confidence * 100
        )}% confidence — ${security.reason}`;


    /* SENTIMENT */

    document.getElementById(
        "sentimentValue"
    ).textContent =
        formatText(
            data.sentiment.label
        );


    /* TASKS */

    renderTasks(data.action_items);


    /* DEADLINES */

    renderDeadlines(data.deadlines);


    /* CALENDAR */

    renderCalendar(data.calendar_event);


    /* SMART REPLY */

    document.getElementById(
        "replySubject"
    ).textContent =
        "Subject: " +
        data.smart_reply.subject;

    document.getElementById(
        "replyText"
    ).textContent =
        data.smart_reply.reply;


    /* QUICK REPLIES */

    renderQuickReplies(
        data.quick_replies
    );


    /* ACTION */

    document.getElementById(
        "recommendedAction"
    ).textContent =
        formatText(
            data.recommended_action.action
        );

    document.getElementById(
        "actionReason"
    ).textContent =
        data.recommended_action.reason;


    /* FOLLOW UP */

    renderFollowUp(
        data.follow_up
    );


    /* Scroll to results */

    results.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}


/* TASKS */

function renderTasks(tasks) {

    const container =
        document.getElementById("tasks");

    container.innerHTML = "";


    if (!tasks || tasks.length === 0) {

        container.innerHTML =
            emptyMessage("No actionable tasks found.");

        return;
    }


    tasks.forEach(task => {

        const div =
            document.createElement("div");

        div.className =
            "task-item";

        div.innerHTML = `
            <div class="task-check">✓</div>

            <div>
                <div class="task-text">
                    ${escapeHTML(task.task)}
                </div>

                ${
                    task.deadline
                    ? `
                    <div class="task-deadline">
                        ⏰ ${escapeHTML(task.deadline)}
                    </div>
                    `
                    : ""
                }
            </div>
        `;

        container.appendChild(div);

    });

}


/* DEADLINES */

function renderDeadlines(deadlines) {

    const container =
        document.getElementById("deadlines");

    container.innerHTML = "";


    if (!deadlines || deadlines.length === 0) {

        container.innerHTML =
            emptyMessage("No deadlines detected.");

        return;
    }


    deadlines.forEach(item => {

        const div =
            document.createElement("div");

        div.className =
            "deadline-item";

        div.innerHTML = `
            <div class="deadline-date">
                ⏰ ${escapeHTML(
                    item.date || item.original_text
                )}
            </div>

            <div class="deadline-description">
                ${escapeHTML(
                    item.description
                )}
            </div>
        `;

        container.appendChild(div);

    });

}


/* CALENDAR */

function renderCalendar(event) {

    const container =
        document.getElementById("calendar");

    container.innerHTML = "";


    if (!event || !event.is_event) {

        container.innerHTML =
            emptyMessage(
                "No meeting or calendar event detected."
            );

        return;
    }


    container.innerHTML = `

        <div class="calendar-box">

            <div class="calendar-title">
                📅 ${escapeHTML(
                    event.title || "Calendar Event"
                )}
            </div>

            <div class="calendar-detail">

                ${
                    event.date
                    ? `📆 ${escapeHTML(event.date)}<br>`
                    : ""
                }

                ${
                    event.start_time
                    ? `🕒 ${escapeHTML(event.start_time)}`
                    : ""
                }

                ${
                    event.end_time
                    ? ` - ${escapeHTML(event.end_time)}`
                    : ""
                }

                ${
                    event.location
                    ? `<br>📍 ${escapeHTML(event.location)}`
                    : ""
                }

                ${
                    event.meeting_link
                    ? `<br>🔗 ${escapeHTML(event.meeting_link)}`
                    : ""
                }

            </div>

        </div>
    `;

}


/* QUICK REPLIES */

function renderQuickReplies(replies) {

    const container =
        document.getElementById(
            "quickReplies"
        );

    container.innerHTML = "";


    Object.entries(replies).forEach(
        ([type, text]) => {

            const button =
                document.createElement("button");

            button.className =
                "quick-reply";

            button.innerHTML = `
                <strong>
                    ${formatText(type)}
                </strong>
                <br><br>
                ${escapeHTML(text)}
            `;


            button.addEventListener(
                "click",
                () => {

                    navigator.clipboard.writeText(
                        text
                    );

                    showToast(
                        "Reply copied!"
                    );

                }
            );


            container.appendChild(button);

        }
    );

}


/* FOLLOW UP */

function renderFollowUp(data) {

    const container =
        document.getElementById(
            "followUp"
        );


    if (data.required) {

        container.innerHTML = `

            <div class="follow-up-box">

                <div class="follow-up-yes">
                    🔔 Follow-up Required
                </div>

                <br>

                ${escapeHTML(data.reason)}

                ${
                    data.suggested_date
                    ? `
                        <br><br>
                        Suggested:
                        ${escapeHTML(
                            data.suggested_date
                        )}
                    `
                    : ""
                }

            </div>
        `;

    }

    else {

        container.innerHTML = `

            <div class="follow-up-box">

                <div class="follow-up-no">
                    ✓ No Follow-up Required
                </div>

                <br>

                ${escapeHTML(data.reason)}

            </div>
        `;

    }

}


/* COPY MAIN REPLY */

document.getElementById(
    "copyReply"
).addEventListener(
    "click",
    () => {

        const text =
            document.getElementById(
                "replyText"
            ).textContent;

        navigator.clipboard.writeText(text);

        showToast(
            "Smart reply copied!"
        );

    }
);


/* COLORS */

function getPriorityColor(priority) {

    if (priority === "HIGH")
        return "#ef4444";

    if (priority === "MEDIUM")
        return "#f59e0b";

    return "#22c55e";

}


function getSecurityColor(status) {

    if (status === "PHISHING")
        return "#ef4444";

    if (status === "SUSPICIOUS")
        return "#f59e0b";

    if (status === "SPAM")
        return "#fb7185";

    return "#22c55e";

}


/* UTILITIES */

function formatText(text) {

    return String(text)
        .replaceAll("_", " ")
        .toLowerCase()
        .replace(/\b\w/g, c =>
            c.toUpperCase()
        );

}


function escapeHTML(value) {

    if (value === null ||
        value === undefined) {
        return "";
    }

    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

}


function emptyMessage(text) {

    return `
        <div style="
            color:#697487;
            font-size:12px;
            padding:10px 0;
        ">
            ${escapeHTML(text)}
        </div>
    `;

}


function showToast(message) {

    const toast =
        document.getElementById("toast");

    toast.textContent = message;

    toast.classList.add("show");

    setTimeout(() => {

        toast.classList.remove("show");

    }, 1800);

}