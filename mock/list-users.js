const axios = require("axios");

async function getToken() {
    try {
        const response = await axios.post(
            "https://back-centrale.estim-ecole.com/api/token/pair",
            {
                username: "admin",
                password: "motdepasse"
            }
        );

        console.log("Access Token :");
        console.log(response.data.access);

        console.log("\nRefresh Token :");
        console.log(response.data.refresh);

    } catch (err) {
        console.error(
            err.response?.data || err.message
        );
    }
}

getToken();