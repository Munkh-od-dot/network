function send_post(form) {
    var content = form.querySelector('#post-content').value;
    let data = {
        'content': content,
    };
    if (content.trim().length < 1) {
        alert("Post content is empty!");
        return false;
    }
    fetch('/post/create', {
        method: 'POST',
        cache: 'no-cache',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    }).then(response => response.json())
        .then(result => {
            if (!result.error) {
                console.log("send_post", result.post_id);
                form.querySelector('#post-content').value = '';

                var li = document.createElement("li");
                li.setAttribute("class", "list-group-item mt-3");
                li.setAttribute("data-id", result.post_id);
                li.innerHTML = result.data;
                document.querySelector("#all-posts").prepend(li);

                li.querySelector(".post-like").onclick = function () {
                    like_post(this);
                };
                li.querySelector(".post-edit").onclick = function () {
                    edit_post(li);
                };
            } else {
                console.log(result.error);
            }
        }).catch(error => {
            console.log(error);
            alert(error);
        });

    return false;
}

function edit_post(li) {
    var post_id = li.dataset.id;
    var edit_or_save = li.querySelector(".post-edit");
    var text_area = li.querySelector("#post-edit-" + post_id);
    var p_tag = li.querySelector("#post-view-" + post_id);

    if (text_area.getAttribute("class") == "form-control") {
        p_tag.removeAttribute("class");
        text_area.setAttribute("class", "form-control hidden");
        edit_or_save.innerHTML = "<span>Edit</span>";

        save_post(post_id, text_area.value, p_tag);
    } else {
        p_tag.setAttribute("class", "hidden");
        text_area.setAttribute("class", "form-control");
        edit_or_save.innerHTML = "<span>Save</span>";
    }
}

function save_post(post_id, content, element) {
    let data = {
        'post_id': post_id,
        'content': content,
    };
    if (post_id < 1 || content.trim().length < 1) {
        alert("Post is empty!");
        return false;
    }
    fetch('/post/update/' + post_id, {
        method: 'POST',
        cache: 'no-cache',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    }).then(response => response.json())
        .then(result => {
            if (!result.error) {
                console.log("save_post", result.post_id);
                element.innerHTML = result.data;
            } else {
                console.log(result.error);
            }
        }).catch(error => {
            console.log(error);
            alert(error);
        });

    return false;
}

function like_post(element) {
    var post_id = element.dataset.id;
    if (post_id < 1) {
        alert("Post is empty!");
        return false;
    }

    var like_method = element.querySelector(".post-like-label").innerHTML.toLowerCase();
    fetch('/post/' + like_method + '/' + post_id, {
        method: 'POST',
        cache: 'no-cache',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({})
    }).then(response => response.json())
        .then(result => {
            if (!result.error) {
                console.log("like_post", result.post_id);
                element.querySelector(".post-like-num").innerHTML = result.like_count;
                element.querySelector(".post-like-label").innerHTML = result.label;
            } else {
                console.log(result.error);
            }
        }).catch(error => {
            console.log(error);
            alert(error);
        });

    return false;
}

function follow_profile(element) {
    var user_id = element.dataset.id;
    if (user_id < 1) {
        alert("User is not selected!");
        return false;
    }

    var follow_method = element.querySelector("span").innerHTML.toLowerCase();
    fetch('/user/' + follow_method + '/' + user_id, {
        method: 'POST',
        cache: 'no-cache',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({})
    }).then(response => response.json())
        .then(result => {
            if (!result.error) {
                console.log("follow_profile", user_id, result.followers);
                document.querySelector("#user-followers-num").innerHTML = result.followers;
                element.querySelector("span").innerHTML = result.label;
            } else {
                console.log(result.error);
            }
        }).catch(error => {
            console.log(error);
            alert(error);
        });

    return false;
}

document.addEventListener('DOMContentLoaded', function () {
    let post_create = document.querySelector("#post_create");
    if (post_create) {
        post_create.onsubmit = function () {
            return send_post(this);
        };
    }
    let all_posts = document.querySelector("#all-posts");
    if (all_posts) {
        var lis = all_posts.querySelectorAll("li");
        lis.forEach(li => {
            li.querySelector(".post-like").onclick = function () {
                like_post(this);
            };
            var btn = li.querySelector(".post-edit");
            if (btn) {
                btn.onclick = function () {
                    edit_post(li);
                };
            }
        });
    }
    let followButton = document.querySelector("#profile-follow");
    if (followButton) {
        followButton.onclick = function () {
            follow_profile(this);
        }
    }
});

