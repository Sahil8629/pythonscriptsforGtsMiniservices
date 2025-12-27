// useEffect(() => {
//   fetch("https://api.github.com/users/octocat")
//     .then(res => res.json())
//     .then(data => {
//       console.log("All keys:", Object.keys(data));
//       console.log("Prototype:", Object.getPrototypeOf(data));
//       console.log("Avatar:", data.avatar_url);
//     });
// }, []);
fetch("https://api.github.com/users/octocat")
  .then(res => res.json())
  .then(data => {
    console.log(data); // Entire object
    console.log(Object.keys(data)); // List of all keys
    console.log(Object.getPrototypeOf(data)); // Prototype of the object
    console.log(data.login); // Access single property
    console.log(data.avatar_url); // Access avatar URL
  });
