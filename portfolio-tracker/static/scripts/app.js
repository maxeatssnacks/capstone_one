$('#add-to-port').click(function () {
    $('#user_asset_form').toggle(); // This toggles the visibility of the form
    $('#add-to-port').toggleClass('clickedBtn')
});

$('tbody').on('click', '.edit', function () {
    var user_asset_id = $(this).closest('tr').data('id');
    window.location.href = `/edit-asset/${user_asset_id}`;
});

$('tbody').on('click', '.delete', function () {
    var user_asset_id = $(this).closest('tr').data('id');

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