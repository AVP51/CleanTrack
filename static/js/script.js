function getLocation() {

    if (navigator.geolocation) {

        navigator.geolocation.getCurrentPosition(

            function (position) {

                document.getElementById("latitude").value =
                    position.coords.latitude;

                document.getElementById("longitude").value =
                    position.coords.longitude;

                alert("Location detected successfully!");

            },

            function (error) {

                alert("Unable to detect location. Please allow location access.");

            }

        );

    } else {

        alert("Geolocation is not supported by your browser.");

    }
}