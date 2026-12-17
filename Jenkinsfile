// TaskFlow CI pipeline.
// Checks out the code, runs the unit tests in a virtual environment,
// publishes the JUnit test report and archives a versioned package.
pipeline {
    agent any

    options {
        skipDefaultCheckout()   // the Checkout stage checks out the code explicitly
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        VENV = '.venv'
        PACKAGE = "taskflow-${env.BUILD_NUMBER}.tar.gz"
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Set up Python') {
            steps {
                sh '''
                    python3 -m venv "$VENV"
                    "$VENV/bin/pip" install --quiet -r requirements-dev.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    rm -rf reports
                    "$VENV/bin/python" -m pytest --junitxml=reports/junit.xml
                '''
            }
        }

        stage('Package') {
            steps {
                sh '''
                    rm -f taskflow-*.tar.gz
                    tar -czf "$PACKAGE" --exclude=__pycache__ app wsgi.py requirements.txt README.md
                '''
                archiveArtifacts artifacts: env.PACKAGE, fingerprint: true
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
        }
        success {
            echo "PASS: build ${env.BUILD_NUMBER} passed its tests and archived ${env.PACKAGE}"
        }
        failure {
            echo "FAIL: build ${env.BUILD_NUMBER} failed; see Test Result and Console Output"
        }
    }
}
