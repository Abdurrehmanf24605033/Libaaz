#!/bin/bash
# Quick rebuild for Expo 51 (stable) - fixes Android build errors
cd "$(dirname "$0")"

echo "1. Removing old deps and build artifacts..."
rm -rf node_modules
rm -f package-lock.json
rm -rf android
rm -rf ios
rm -rf .expo

echo "2. Installing Expo 51 compatible packages..."
npm install

echo "3. Regenerating native projects..."
npx expo prebuild --clean

echo "4. Running Android build..."
npx expo run:android
