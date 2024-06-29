$(document).ready(function () {
    var $form = $('#user_asset_form');
    var $addToPortBtn = $('#add-to-port');

    $addToPortBtn.click(function (e) {
        e.preventDefault();
        $form.toggleClass('show-form');
        $(this).toggleClass('clickedBtn');
        console.log('Button clicked, form visibility toggled'); // Add this line for debugging
    });

    // If the form has errors (show-form class is present), make sure the button reflects that
    if ($form.hasClass('show-form')) {
        $addToPortBtn.addClass('clickedBtn');
    }

    console.log('Form is now ' + ($form.hasClass('show-form') ? 'visible' : 'hidden'));
});

$('tbody').on('click', '.edit', function () {
    var user_asset_id = $(this).closest('tr').data('id');
    console.log(`/edit-asset/${user_asset_id}`)
    console.log(user_asset_id)
    window.location.href = `/edit-asset/${user_asset_id}`;
});

$('tbody').on('click', '.delete', function () {
    var user_asset_id = $(this).closest('tr').data('id');
    console.log("You are clicking me the delete button")
    console.log(user_asset_id)
    $.ajax({
        url: `/delete-asset/${user_asset_id}`,
        type: 'POST',
        success: function (response) {
            window.location.reload();  // Reload the page or update the UI as needed
        },
        error: function (xhr, status, error) {
            alert("An error occurred while deleting the asset.");
            console.log(error);
        }
    });
});

$('#update-prices').on('click', function () {
    $.ajax({
        url: '/update-prices',
        type: 'GET',
        success: function () {
            window.location.reload()
            console.log("Prices updated successfully.");
        },
        error: function (xhr, status, error) {
            alert("An error occurred while updating the prices.");
            console.log("Status:", status);
            console.log("Error:", error);
            console.log("Response:", xhr.responseText);
        }
    });
});