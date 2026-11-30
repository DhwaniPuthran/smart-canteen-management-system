function btnPlaceOrder()
{
    // event.preventDefault();

    let name = document.getElementById("name").value;
    let student_id = document.getElementById("student_id").value;
    let pickup = document.getElementById("pickup").value;
    let quantity = document.getElementById("quantity").value;
    let food = document.getElementById("food").value;

    if (name == "")
    {
        document.getElementById("name_error").innerHTML="* Name Is Required"
        return false;
    }
    else if (student_id == "")
    {
        document.getElementById("student_id_error").innerHTML="* Student ID Is Required"
        return false;
    } 
    else if (quantity == "")
    {
        document.getElementById("quantity_error").innerHTML="* Quantity Is Required"
        return false;
    } 
    else if (pickup == "")
    {
        document.getElementById("pickup_error").innerHTML="* Student ID Is Required"
        return false;
    }
    else if (food == "")
    {
        document.getElementById("food_error").innerHTML="* Select Food"
        return false;
    } 
    else
    {
        let amt = 0
        if(food == "Masala Dhosa")
        {
            amt = 60 * quantity
        }
        else if(food == "Veg Sandwich")
        {
            amt = 50 * quantity
        }
        else if(food == "Paneer Roll")
        {
            amt = 45 * quantity
        }
        else if(food == "Cold Coffee")
        {
            amt = 80 * quantity
        }
        alert("Order placed successfully!");
        alert("Student's Name : "+name + "\n"+
        "Student's ID : "+student_id + "\n"+
        "Food Ordered : "+food + "\n"+
        "Quantity : "+quantity + "\n"+
        "Pickup Time : "+pickup + "\n"
        );
        alert("Your Total Amount is : "+amt)
        return true;
    }
}
function btnReset()
{
    let name = document.getElementById("name").value;
    let student_id = document.getElementById("student_id").value;
    let pickup = document.getElementById("pickup").value;
    let quantity = document.getElementById("quantity").value;
    let food = document.getElementById("food").value;
    name ="";
    student_id = "";
    pickup = "";
    quantity="";
    food = "";  
}