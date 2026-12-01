
// ADD ANOTHER FOOD ITEM

function addFood() {

    const container = document.getElementById("food-container");

    const firstRow = container.querySelector(".food-row");

    const newRow = firstRow.cloneNode(true);

    // Reset food selection
    newRow.querySelector(".food-select").selectedIndex = 0;

    // Reset quantity
    newRow.querySelector(".food-quantity").value = 1;

    container.appendChild(newRow);
}


// REMOVE FOOD ITEM

function removeFood(button) {

    const container = document.getElementById("food-container");

    const rows = container.querySelectorAll(".food-row");

    if (rows.length > 1) {

        button.closest(".food-row").remove();

    } else {

        alert("At least one food item is required!");

    }
}


// PLACE ORDER VALIDATION

function btnPlaceOrder() {

    let name = document.getElementById("name").value.trim();

    let student_id = document.getElementById("student_id").value.trim();

    let pickup = document.getElementById("pickup").value;

    let rows = document.querySelectorAll(".food-row");

    let food_error = document.getElementById("food_error");

    // Clear previous errors

    document.getElementById("name_error").innerHTML = "";
    document.getElementById("student_id_error").innerHTML = "";
    document.getElementById("quantity_error").innerHTML = "";
    document.getElementById("pickup_error").innerHTML = "";
    food_error.innerHTML = "";

    // Validate student name

    if (name === "") {

        document.getElementById("name_error").innerHTML =
            "* Name Is Required";

        return false;
    }

    // Validate student ID

    if (student_id === "") {

        document.getElementById("student_id_error").innerHTML =
            "* Student ID Is Required";

        return false;
    }

    // Validate pickup time

    if (pickup === "") {

        document.getElementById("pickup_error").innerHTML =
            "* Pickup Time Is Required";

        return false;
    }

    let totalAmount = 0;

    let orderDetails = "";

    // Validate and calculate each food item

    for (let i = 0; i < rows.length; i++) {

        let foodSelect = rows[i].querySelector(".food-select");

        let quantityInput = rows[i].querySelector(".food-quantity");

        let selectedFood = foodSelect.options[foodSelect.selectedIndex];

        let foodId = foodSelect.value;

        let quantity = Number(quantityInput.value);

        if (foodId === "") {

            food_error.innerHTML =
                "* Please select food for item " + (i + 1);

            return false;
        }

        if (quantityInput.value === "" ||
            !Number.isInteger(quantity) ||
            quantity < 1) {

            food_error.innerHTML =
                "* Enter a valid quantity for item " + (i + 1);

            quantityInput.focus();

            return false;
        }

        // Get food name and price from database-generated option

        let foodName = selectedFood.text.trim();

        let price = Number(selectedFood.dataset.price);

        let itemAmount = price * quantity;

        totalAmount += itemAmount;

        orderDetails +=
            "\n" + (i + 1) + ". " + foodName +
            "\n   Quantity: " + quantity +
            "\n   Amount: ₹" + itemAmount + "\n";

    }

    // Display order confirmation

    alert("Order placed successfully!");

    alert(
        "Student Name: " + name +
        "\nStudent ID: " + student_id +
        "\n\nFood Ordered:\n" + orderDetails +
        "\nPickup Time: " + pickup +
        "\n\nTotal Food Amount: ₹" + totalAmount
    );

    return true;
}


// RESET FORM

function btnReset() {

    document.getElementById("name_error").innerHTML = "";

    document.getElementById("student_id_error").innerHTML = "";

    document.getElementById("quantity_error").innerHTML = "";

    document.getElementById("pickup_error").innerHTML = "";

    document.getElementById("food_error").innerHTML = "";

}
