pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Install Dependencies') {
            steps {
                bat 'python -m venv venv && venv\\Scripts\\activate && pip install -r requirements.txt'
            }
        }
        stage('Run Unit Tests') {
            steps {
                bat 'venv\\Scripts\\activate && pytest -v'
            }
        }
    }
}