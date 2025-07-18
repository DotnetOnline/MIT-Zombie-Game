import random

first_names = [
    "Aiden", "Brielle", "Caleb", "Delilah", "Elias", "Fiona", "Grayson", "Harper", "Isaac", "Jade",
    "Kai", "Layla", "Mason", "Nora", "Owen", "Penelope", "Quinn", "Ryder", "Sophia", "Tristan",
    "Uma", "Victor", "Willow", "Xander", "Yara", "Zane", "Alice", "Brandon", "Chloe", "Damien",
    "Eva", "Felix", "Gemma", "Hayden", "Ivy", "Julian", "Kira", "Liam", "Mia", "Nolan",
    "Olive", "Parker", "Ruby", "Sean", "Talia", "Uriel", "Vanessa", "Wyatt", "Zara", "Abram",
    "Bethany", "Connor", "Daphne", "Emmett", "Freya", "Gideon", "Hazel", "Ian", "Jocelyn", "Kellan",
    "Lila", "Miles", "Naomi", "Omar", "Phoebe", "Reed", "Stella", "Theo", "Ulises", "Veronica",
    "Wesley", "Ximena", "Yosef", "Zoe", "Adam", "Bella", "Cole", "Diana", "Elliot", "Flora",
    "Garrett", "Hannah", "Israel", "Jasmine", "Keegan", "Lucia", "Mateo", "Noelle", "Orion", "Paige",
    "Roman", "Sage", "Trevor", "Ursula", "Valentina", "Wade", "Xenia", "Yvonne", "Zachary", "Alan",
    "Beatrice", "Cyrus", "Denise", "Everett", "Fallon", "Gracie", "Holden", "Ingrid", "Jolie", "Kobe",
    "Lacey", "Malcolm", "Nina", "Otis", "Priscilla", "Quentin", "Rosalie", "Silas", "Tessa", "Uriah",
    "Veda", "Winston", "Xiomara", "Yahir", "Zoey", "Asher", "Bianca", "Cameron", "Daisy", "Eden",
    "Finley", "Georgia", "Hunter", "Isla", "Jonah", "Kaitlyn", "Leo", "Melody", "Nehemiah", "Oakley",
    "Piper", "Quincy", "Rowan", "Selena", "Tobias", "Una", "Violet", "Walker", "Xander", "Yasmin",
    "Zeke", "Anya", "Benson", "Celia", "Desmond", "Elena", "Francis", "Gwen", "Heath", "Indira",
    "Jeremiah", "Kendall", "Lorenzo", "Millie", "Nova", "Oscar", "Paisley", "Rafael", "Simone", "Tyson",
    "Uri", "Vivian", "Willa", "Xia", "Yaretzi", "Zion", "Ari", "Bria", "Cade", "Dorian",
    "Elsie", "Finn", "Gianna", "Harvey", "Imani", "Jasper", "Karina", "Landon", "Madeline", "Nico",
    "Ophelia", "Presley", "Rocco", "Sienna", "Troy", "Ulric", "Valerie", "Wylie", "Xochitl", "Yuri",
    "Zara", "Avery", "Blair", "Chance", "Dakota", "Eli", "Frida", "Graham", "Harmony", "Irina",
    "Jace", "Kiana", "Levi", "Mira", "Nash", "Oaklyn", "Phoenix", "Quentin", "Raya", "Skylar",
    "Tatum", "Ulysses", "Vincenzo", "Wren", "Xyla", "Yoseph", "Zuri", "Amari", "Brinley", "Clay",
    "Delaney", "Enzo", "Farrah", "Gideon", "Harlow", "Ignacio", "Jael", "Kenna", "Lincoln", "Marley",
    "Nathalia", "Orin", "Poppy", "Reese", "Spencer", "Trinity", "Uria", "Vienna", "Wylder", "Xavi",
    "Yana", "Zaden", "Aaliyah", "Brayden", "Cassandra", "Devon", "Eliza", "Flynn", "Giovanni", "Haven",
    "Iker", "Jada", "Kaiden", "Leona", "Maddox", "Nyla", "Omari", "Pearl", "Remy", "Soren",
    "Thalia", "Ulani", "Viola", "Whitney", "Ximeno", "Yuliana", "Zavier", "Alec", "Bailey", "Cleo",
    "Dante", "Evangeline", "Frankie", "Greta", "Henrik", "Iliana", "Julius", "Kallie", "Lukas", "Mckenna"
]

last_names = [
    "Anderson", "Bennett", "Carson", "Dominguez", "Edwards", "Foster", "Garcia", "Hall", "Irwin", "Jenkins",
    "Kim", "Lewis", "Morgan", "Nelson", "Ortiz", "Patel", "Quinn", "Reyes", "Smith", "Taylor",
    "Underwood", "Vasquez", "White", "Xu", "Young", "Zimmerman", "Alvarez", "Brooks", "Cruz", "Davis",
    "Evans", "Flores", "Green", "Harris", "Ingram", "Jackson", "King", "Lee", "Mitchell", "Nguyen",
    "Owens", "Price", "Rivera", "Sanders", "Torres", "Ulrich", "Vaughn", "Walker", "Xu", "Yang",
    "Zimmerman", "Austin", "Brown", "Campbell", "Daniels", "Ellis", "Franklin", "Grant", "Hayes", "Johnson",
    "Kelley", "Larson", "Martinez", "Nichols", "O'Brien", "Perez", "Ramirez", "Scott", "Thomas", "Uribe",
    "Vega", "Ward", "Xu", "Yates", "Ziegler", "Armstrong", "Burke", "Clayton", "Dalton", "Ewing",
    "Foster", "Gibson", "Holmes", "Irving", "Jefferson", "Knox", "Long", "Moore", "Nash", "Osborn",
    "Pope", "Riley", "Steele", "Turner", "Valentine", "Webb", "Xu", "York", "Zuniga", "Abbott",
    "Ballard", "Conway", "Doyle", "Emerson", "Finch", "Gaines", "Hogan", "Iverson", "Jordan", "Kramer",
    "Logan", "Mann", "Nunez", "Ortega", "Powers", "Rios", "Singleton", "Tate", "Underhill", "Vance",
    "West", "Xu", "Yoder", "Zamora", "Adams", "Baxter", "Cannon", "Dixon", "Ellison", "Ferguson",
    "Griffin", "Henderson", "Ivy", "Jennings", "Klein", "Lopez", "Marquez", "Navarro", "Owens", "Padilla",
    "Quintana", "Reynolds", "Santiago", "Todd", "Upton", "Vincent", "Wilkins", "Xie", "Yeager", "Zhang",
    "Archer", "Bishop", "Caldwell", "Delgado", "Espinoza", "Frye", "Galloway", "Hayden", "Isaacs", "Justice",
    "Kaiser", "Leon", "Mayer", "Noble", "Ochoa", "Parrish", "Quick", "Rasmussen", "Strong", "Trevino",
    "Utley", "Villarreal", "Wagner", "Xiong", "Yanez", "Zepeda", "Allen", "Baldwin", "Carter", "Diaz",
    "Estrada", "Fischer", "Gonzales", "Hamilton", "Hoffman", "James", "Kirk", "Love", "Morris", "Newton",
    "Owings", "Perkins", "Randolph", "Salazar", "Talley", "Usher", "Valenzuela", "Watson", "Xu", "Yost"
]

full_names = [f"{random.choice(first_names)} {random.choice(last_names)}" for _ in range(1000)]

file_path = "data/full_names.csv"
with open(file_path, "w") as f:
    for i, name in enumerate(full_names, 1):
        f.write(f"{i}. {name}\n")
