# role -> list of (skill, what to do, practice project)
ROLES = {
 "Web Developer": [("html","Learn semantic tags and forms","Personal home page"),("css","Practise flexbox, grid and media queries","Responsive landing page"),("javascript","Study DOM, events and fetch","To-do app"),("git","Commit, branch and open pull requests","Publish a repo on GitHub"),("python","Cover functions, lists and dictionaries","Command-line quiz"),("flask","Build routes, templates and sessions","Blog with login"),("sql","Write joins and constraints","Library database")],
 "Data Analyst": [("excel","Use pivot tables and lookups","Expense dashboard"),("sql","Practise grouping and joins","Sales queries"),("python","Learn core syntax","CSV cleaner"),("pandas","Clean and aggregate data","Exam results analysis"),("statistics","Review averages, spread and correlation","Survey report"),("visualization","Choose clear chart types","City weather charts")],
 "ML Engineer": [("python","Master functions and classes","Utility library"),("statistics","Study probability and distributions","Coin toss simulator"),("pandas","Prepare datasets","Data cleaning notebook"),("machine learning","Learn regression, trees and evaluation","House price predictor"),("sql","Pull training data","Feature query set"),("git","Version your experiments","Reproducible ML repo")],
}
QUIZ = [
 ("Which HTTP method is meant for creating data?",["GET","POST","HEAD"],1),
 ("What does SQL's WHERE clause do?",["Filters rows","Sorts rows","Creates tables"],0),
 ("Which Python type is immutable?",["list","dict","tuple"],2),
 ("Which command records staged changes in Git?",["git add","git commit","git push"],1),
 ("How should passwords be stored?",["As plain text","Base64 encoded","As salted hashes"],2),
 ("In the STAR method, what does R stand for?",["Reason","Result","Role"],1),
]
