// test-firebase.js
import { initializeApp } from "firebase/app";
import { getFirestore, collection, addDoc } from "firebase/firestore";

const firebaseConfig = {
    apiKey: "AIzaSyDG4ea9cWX6Ph4W_3MdDGhAon0vO_xOgvk",
    authDomain: "projeto-banco-ef92a.firebaseapp.com",
    projectId: "projeto-banco-ef92a",
    storageBucket: "projeto-banco-ef92a.firebasestorage.app",
    messagingSenderId: "468037832780",
    appId: "1:468037832780:web:791be192587946494224e9",
    measurementId: "G-4RV0XN7BBH"
};

console.log("Initializing Firebase...");
const app = initializeApp(firebaseConfig);
const db = getFirestore(app);

async function testWrite() {
    try {
        console.log("Attempting to write to 'diagnostics' collection...");
        const docRef = await addDoc(collection(db, "diagnostics"), {
            message: "Hello from local test script!",
            timestamp: new Date().toISOString(),
            status: "success"
        });
        console.log("✅ Document written with ID: ", docRef.id);
        console.log("If you see this, Firebase is CONNECTED and WRITABLE.");
        process.exit(0);
    } catch (e) {
        console.error("❌ Error adding document: ", e);
        process.exit(1);
    }
}

testWrite();
