"""CareerOS skill knowledge base: prerequisites, effort, topics and portfolio projects.
Keys match utils.skill_extractor.SKILL_CATALOG names. Hours are beginner-to-job-ready estimates."""

def _k(pre, hrs, topics, project):
    return {'pre': pre, 'hrs': hrs, 'topics': topics.split('|'), 'project': project}

KB = {
 'Python': _k([], 40, 'Syntax, data types, control flow|Functions, modules, file handling|OOP, exceptions, virtual environments', 'CLI expense tracker with file storage and unit tests'),
 'C': _k([], 40, 'Pointers and memory|Arrays, strings, structs|File I/O and modular programs', 'Student record manager in C using files'),
 'C++': _k([], 45, 'STL containers and algorithms|Classes, inheritance, templates|Memory management and RAII', 'Library management system using STL'),
 'Java': _k([], 50, 'Core syntax and OOP|Collections and exceptions|Streams, multithreading basics', 'Banking console app with layered classes and JUnit tests'),
 'JavaScript': _k([], 40, 'ES6+ syntax, DOM, events|Async JS: promises, fetch|Modular code and browser debugging', 'Interactive to-do app with API data'),
 'TypeScript': _k(['JavaScript'], 20, 'Types, interfaces, generics|Typing functions and objects|Migrating a JS project', 'Convert a JavaScript app to TypeScript'),
 'SQL': _k([], 25, 'SELECT, WHERE, ORDER BY, GROUP BY|JOINs and subqueries|Indexes, window functions', 'Analyse a sales dataset with 15 meaningful queries'),
 'MySQL': _k(['SQL'], 15, 'Install, schemas and constraints|Stored procedures, views|Backup and optimisation basics', 'Normalised e-commerce schema with sample queries'),
 'PostgreSQL': _k(['SQL'], 18, 'Data types, JSONB|CTEs, window functions|Indexes and EXPLAIN', 'Analytics database with query-performance notes'),
 'MongoDB': _k([], 20, 'Documents and collections|CRUD and aggregation pipeline|Schema design and indexing', 'Blog backend with MongoDB and a REST API'),
 'DBMS': _k([], 30, 'ER model, keys, normalisation|Transactions and ACID|Indexing and concurrency control', 'Design and normalise a college database to 3NF'),
 'NumPy': _k(['Python'], 12, 'Arrays and broadcasting|Vectorised operations|Linear algebra basics', 'Image filters implemented with NumPy only'),
 'Pandas': _k(['Python'], 20, 'DataFrames, indexing, filtering|Cleaning and merging data|GroupBy and time series', 'Clean and analyse a public dataset in a notebook'),
 'Matplotlib': _k(['Python', 'NumPy'], 10, 'Line, bar, scatter plots|Subplots and styling|Telling a story with charts', 'Visual dashboard of a dataset (6 charts)'),
 'Machine Learning': _k(['Python', 'NumPy', 'Pandas'], 60, 'Supervised vs unsupervised learning|Train/validation/test and metrics|Overfitting, cross-validation, tuning', 'End-to-end ML model with evaluation report'),
 'Scikit-learn': _k(['Machine Learning'], 25, 'Pipelines and preprocessing|Model selection and GridSearch|Ensembles and model persistence', 'Prediction pipeline with a saved model and metrics'),
 'Regression': _k(['Machine Learning'], 15, 'Linear and polynomial regression|Regularisation (Ridge, Lasso)|Error metrics: MAE, RMSE, R2', 'House-price predictor with error analysis'),
 'Classification': _k(['Machine Learning'], 15, 'Logistic regression, trees, KNN|Precision, recall, ROC-AUC|Handling class imbalance', 'Churn or placement classifier with threshold tuning'),
 'Deep Learning': _k(['Machine Learning'], 60, 'Neural networks and backpropagation|CNNs and RNN basics|Regularisation and training tricks', 'Image classifier trained from scratch'),
 'TensorFlow': _k(['Deep Learning'], 30, 'Tensors and Keras API|Custom training loops|Saving and serving models', 'Keras CNN deployed behind a small API'),
 'PyTorch': _k(['Deep Learning'], 30, 'Tensors, autograd|nn.Module and DataLoader|Training and evaluation loops', 'PyTorch text or image classifier'),
 'NLP': _k(['Machine Learning'], 45, 'Tokenisation, TF-IDF, embeddings|Text classification|Transformers basics', 'Resume or review classifier using TF-IDF and embeddings'),
 'Git': _k([], 8, 'Commit, branch, merge|Resolving conflicts|Pull requests and clean history', 'Contribute 3 small PRs to an open-source repo'),
 'GitHub': _k(['Git'], 6, 'Repos, README, issues|Pull requests and reviews|GitHub Actions basics', 'Polished portfolio repo with CI badge'),
 'Docker': _k([], 15, 'Images, containers, volumes|Writing a Dockerfile|docker-compose multi-service apps', 'Containerise a Flask app with a database'),
 'Microsoft Azure': _k([], 30, 'Core services: compute, storage, networking|Deploying a web app|Monitoring and cost basics', 'Deploy a web app on Azure App Service'),
 'Streamlit': _k(['Python'], 8, 'Widgets and layout|Caching and session state|Deploying a Streamlit app', 'Interactive data app with file upload'),
 'Data Structures': _k([], 60, 'Arrays, linked lists, stacks, queues|Trees, heaps, hash tables|Graphs and traversal', 'Implement core structures and solve 50 practice problems'),
 'Algorithms': _k(['Data Structures'], 50, 'Sorting and searching|Recursion, DP, greedy|Complexity analysis', 'Solve 60 problems across patterns and write notes'),
 'Data Structures & Algorithms': _k([], 100, 'Core structures: arrays to graphs|Patterns: two pointers, DP, backtracking|Timed mock interviews', 'Solve 100+ problems; track on LeetCode or similar'),
 'Object-Oriented Programming': _k([], 20, 'Classes, objects, encapsulation|Inheritance and polymorphism|SOLID and design patterns', 'Parking-lot system with clean class design'),
 'Operating Systems': _k([], 30, 'Processes, threads, scheduling|Memory management, paging|Deadlocks and synchronisation', 'Simulate CPU scheduling algorithms'),
 'Computer Networks': _k([], 30, 'OSI/TCP-IP layers|HTTP, DNS, TCP/UDP|Subnetting and security basics', 'Chat app using sockets plus a packet-capture report'),
}

SOFT = {
 'Communication': _k([], 10, 'Structuring clear explanations|Writing concise emails and reports|Presenting to a small audience', 'Record a 3-minute project walkthrough and get feedback'),
 'Leadership': _k([], 12, 'Owning outcomes|Delegation and feedback|Running a small team or club task', 'Lead a team project with defined roles and a retrospective'),
 'Teamwork': _k([], 8, 'Collaboration tools and git workflow|Active listening|Conflict resolution', 'Complete a group project with documented contributions'),
 'Problem Solving': _k([], 15, 'Breaking problems into parts|Reasoning aloud|Reviewing alternative solutions', 'Write up 5 solved problems with trade-offs'),
 'Analytical Thinking': _k([], 12, 'Reading data critically|Forming and testing hypotheses|Summarising findings', 'Analyse a dataset and present 3 insights'),
 'Adaptability': _k([], 8, 'Learning a new tool quickly|Handling changing requirements|Reflecting on feedback', 'Learn a new framework in a week and document it'),
}
