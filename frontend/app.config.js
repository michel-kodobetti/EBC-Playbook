module.exports = ({ config }) => ({
  ...config,
  experiments: {
    ...config.experiments,
    ...(process.env.EXPO_PUBLIC_DEMO_MODE === "true"
      ? { baseUrl: "/EBC-Playbook" }
      : {}),
  },
});
